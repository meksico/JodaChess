import {
  AuthCancelledError,
  AuthConfigurationError,
  type AuthIdentity,
  type AuthPort,
  type AuthProviderMode,
  type AuthState,
  type FirebaseWebConfig,
  type RuntimeAuthConfig,
} from '../ports/authPort';

const DEFAULT_DEV_EMAIL = 'player@jodachess.local';
const FIREBASE_APP_NAME = 'jodachess-web';
const DEFAULT_AUTH_INIT_TIMEOUT_MS = 10_000;

function formatErrorMessage(err: unknown): string {
  if (err instanceof Error && err.message.trim()) {
    return err.message.trim();
  }
  return String(err || 'Unknown Firebase Auth error');
}

function withTimeout<T>(promise: Promise<T>, timeoutMs: number, label: string): Promise<T> {
  return new Promise<T>((resolve, reject) => {
    const timer = globalThis.setTimeout(() => {
      reject(new Error(`${label} timed out after ${timeoutMs}ms`));
    }, timeoutMs);
    promise.then(
      (value) => {
        globalThis.clearTimeout(timer);
        resolve(value);
      },
      (err: unknown) => {
        globalThis.clearTimeout(timer);
        reject(err);
      },
    );
  });
}

export interface FirebaseUserLike {
  uid: string;
  email: string | null;
  displayName: string | null;
  getIdToken(forceRefresh?: boolean): Promise<string>;
}

export interface FirebaseAuthInstanceLike {
  currentUser: FirebaseUserLike | null;
}

export interface FirebaseSdkBridge {
  initAuth(config: FirebaseWebConfig): Promise<FirebaseAuthInstanceLike>;
  onIdTokenChanged(
    auth: FirebaseAuthInstanceLike,
    callback: (user: FirebaseUserLike | null) => void,
  ): () => void;
  getRedirectResult(auth: FirebaseAuthInstanceLike): Promise<FirebaseUserLike | null>;
  signInWithGooglePopup(auth: FirebaseAuthInstanceLike): Promise<FirebaseUserLike>;
  signInWithGoogleRedirect(auth: FirebaseAuthInstanceLike): Promise<void>;
  signOut(auth: FirebaseAuthInstanceLike): Promise<void>;
}

function getFirebaseErrorCode(err: unknown): string {
  if (typeof err === 'object' && err !== null && 'code' in err) {
    const code = (err as { code?: unknown }).code;
    if (typeof code === 'string') {
      return code;
    }
  }
  return '';
}

function deriveDisplayName(email: string, displayName: string | null): string {
  if (displayName && displayName.trim()) {
    return displayName.trim();
  }
  const local = email.split('@')[0]?.replace(/[._]/g, ' ').trim();
  return local || 'Chess Player';
}

export function readEnvFirebaseConfig(): FirebaseWebConfig | null {
  const env = import.meta.env;
  const apiKey = env.VITE_FIREBASE_API_KEY?.trim() ?? '';
  const projectId = env.VITE_FIREBASE_PROJECT_ID?.trim() ?? '';
  if (!apiKey || !projectId) {
    return null;
  }
  const authDomain = env.VITE_FIREBASE_AUTH_DOMAIN?.trim() || `${projectId}.firebaseapp.com`;
  const appId = env.VITE_FIREBASE_APP_ID?.trim() || null;
  return { apiKey, authDomain, projectId, appId };
}

export async function fetchRuntimeAuthConfig(
  fetchImpl: typeof fetch = fetch,
): Promise<RuntimeAuthConfig> {
  const envConfig = readEnvFirebaseConfig();
  try {
    const response = await fetchImpl('/api/auth/config', {
      headers: { Accept: 'application/json' },
    });
    if (response.ok) {
      const payload = (await response.json()) as Partial<RuntimeAuthConfig>;
      const authProvider: AuthProviderMode =
        payload.authProvider === 'firebase' ? 'firebase' : 'dev';
      const resolvedFirebase =
        authProvider === 'firebase' ? (payload.firebaseConfig ?? envConfig) : null;
      return {
        authProvider,
        firebaseConfig: resolvedFirebase,
      };
    }
  } catch {
    // Offline static preview fallback below
  }
  return {
    authProvider: 'dev',
    firebaseConfig: null,
  };
}

async function createBrowserFirebaseSdkBridge(): Promise<FirebaseSdkBridge> {
  const [appMod, authMod] = await Promise.all([import('firebase/app'), import('firebase/auth')]);

  const buildGoogleProvider = () => {
    const provider = new authMod.GoogleAuthProvider();
    provider.setCustomParameters({ prompt: 'select_account' });
    return provider;
  };

  return {
    async initAuth(config: FirebaseWebConfig): Promise<FirebaseAuthInstanceLike> {
      const existing = appMod.getApps().find((app) => app.name === FIREBASE_APP_NAME);
      const app =
        existing ??
        appMod.initializeApp(
          {
            apiKey: config.apiKey,
            authDomain: config.authDomain,
            projectId: config.projectId,
            ...(config.appId ? { appId: config.appId } : {}),
          },
          FIREBASE_APP_NAME,
        );
      return authMod.getAuth(app) as unknown as FirebaseAuthInstanceLike;
    },
    onIdTokenChanged(auth, callback) {
      return authMod.onIdTokenChanged(
        auth as unknown as Parameters<typeof authMod.onIdTokenChanged>[0],
        (user) => callback(user as unknown as FirebaseUserLike | null),
      );
    },
    async getRedirectResult(auth) {
      const credential = await authMod.getRedirectResult(
        auth as unknown as Parameters<typeof authMod.getRedirectResult>[0],
      );
      return (credential?.user as unknown as FirebaseUserLike | undefined) ?? null;
    },
    async signInWithGooglePopup(auth) {
      const credential = await authMod.signInWithPopup(
        auth as unknown as Parameters<typeof authMod.signInWithPopup>[0],
        buildGoogleProvider(),
      );
      return credential.user as unknown as FirebaseUserLike;
    },
    async signInWithGoogleRedirect(auth) {
      await authMod.signInWithRedirect(
        auth as unknown as Parameters<typeof authMod.signInWithRedirect>[0],
        buildGoogleProvider(),
      );
    },
    async signOut(auth) {
      await authMod.signOut(auth as unknown as Parameters<typeof authMod.signOut>[0]);
    },
  };
}

export class DevAuthClient implements AuthPort {
  readonly provider: AuthProviderMode = 'dev';
  private readonly devEmail: string;
  private readonly listeners = new Set<(state: AuthState) => void>();
  private state: AuthState;

  constructor(devEmail = DEFAULT_DEV_EMAIL) {
    this.devEmail = devEmail;
    this.state = {
      provider: 'dev',
      status: 'authenticated',
      identity: this.buildIdentity(),
      configReady: true,
    };
  }

  private buildIdentity(): AuthIdentity {
    return {
      uid: 'dev-local-player',
      email: this.devEmail,
      displayName: 'Local Tester',
      idToken: `dev:${this.devEmail}`,
    };
  }

  private emit(): void {
    for (const listener of this.listeners) {
      listener(this.state);
    }
  }

  getState(): AuthState {
    return this.state;
  }

  subscribe(listener: (state: AuthState) => void): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  async initialize(): Promise<AuthState> {
    return this.state;
  }

  async getAccessToken(): Promise<string | null> {
    return this.state.identity?.idToken ?? `dev:${this.devEmail}`;
  }

  async signInWithGoogle(): Promise<AuthIdentity> {
    const identity = this.buildIdentity();
    this.state = {
      provider: 'dev',
      status: 'authenticated',
      identity,
      configReady: true,
    };
    this.emit();
    return identity;
  }

  async signOut(): Promise<void> {
    this.state = {
      provider: 'dev',
      status: 'unauthenticated',
      identity: null,
      configReady: true,
    };
    this.emit();
  }
}

export class FirebaseAuthClient implements AuthPort {
  readonly provider: AuthProviderMode = 'firebase';
  private readonly config: FirebaseWebConfig;
  private readonly loadBridge: () => Promise<FirebaseSdkBridge>;
  private readonly initTimeoutMs: number;
  private readonly listeners = new Set<(state: AuthState) => void>();
  private bridge: FirebaseSdkBridge | null = null;
  private authInstance: FirebaseAuthInstanceLike | null = null;
  private unsubscribeTokenListener: (() => void) | null = null;
  private initPromise: Promise<AuthState> | null = null;
  private state: AuthState = {
    provider: 'firebase',
    status: 'loading',
    identity: null,
    configReady: true,
    initError: null,
  };

  constructor(
    config: FirebaseWebConfig,
    loadBridge: () => Promise<FirebaseSdkBridge> = createBrowserFirebaseSdkBridge,
    initTimeoutMs = DEFAULT_AUTH_INIT_TIMEOUT_MS,
  ) {
    this.config = config;
    this.loadBridge = loadBridge;
    this.initTimeoutMs = initTimeoutMs;
  }

  private emit(): void {
    for (const listener of this.listeners) {
      listener(this.state);
    }
  }

  private async toIdentity(
    user: FirebaseUserLike,
    forceRefresh = false,
  ): Promise<AuthIdentity> {
    const idToken = await user.getIdToken(forceRefresh);
    const email = (user.email ?? '').trim().toLowerCase();
    return {
      uid: user.uid,
      email,
      displayName: deriveDisplayName(email, user.displayName),
      idToken,
    };
  }

  getState(): AuthState {
    return this.state;
  }

  subscribe(listener: (state: AuthState) => void): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  async initialize(): Promise<AuthState> {
    if (this.initPromise) {
      return this.initPromise;
    }
    this.initPromise = this.performInitialize();
    return this.initPromise;
  }

  private async performInitialize(): Promise<AuthState> {
    let bridge: FirebaseSdkBridge;
    let auth: FirebaseAuthInstanceLike;
    try {
      bridge = await this.loadBridge();
      this.bridge = bridge;
      auth = await bridge.initAuth(this.config);
      this.authInstance = auth;
    } catch (err) {
      // Refs #26: Never leave Sign-In stuck in 'loading' when Firebase SDK init fails.
      console.error('[JodaChess Auth] Firebase initialization failed:', err);
      this.initPromise = null;
      this.state = {
        provider: 'firebase',
        status: 'unauthenticated',
        identity: null,
        configReady: true,
        initError: formatErrorMessage(err),
      };
      this.emit();
      return this.state;
    }

    try {
      await withTimeout(
        bridge.getRedirectResult(auth),
        this.initTimeoutMs,
        'Firebase redirect check',
      );
    } catch {
      // Ignore benign redirect state errors or slow third-party iframe checks on fresh load
    }

    return new Promise<AuthState>((resolve) => {
      let settled = false;
      const settle = (nextState: AuthState) => {
        if (!settled) {
          settled = true;
          globalThis.clearTimeout(timeoutId);
          resolve(nextState);
        }
      };

      const timeoutId = globalThis.setTimeout(() => {
        if (!settled) {
          console.warn(
            `[JodaChess Auth] Initial session restore timed out after ${this.initTimeoutMs}ms; unlocking sign-in button.`,
          );
          this.state = {
            provider: 'firebase',
            status: 'unauthenticated',
            identity: null,
            configReady: true,
            initError: null,
          };
          this.emit();
          settle(this.state);
        }
      }, this.initTimeoutMs);

      this.unsubscribeTokenListener?.();
      this.unsubscribeTokenListener = bridge.onIdTokenChanged(auth, (fbUser) => {
        void (async () => {
          if (fbUser) {
            try {
              const identity = await this.toIdentity(fbUser);
              this.state = {
                provider: 'firebase',
                status: 'authenticated',
                identity,
                configReady: true,
                initError: null,
              };
            } catch {
              this.state = {
                provider: 'firebase',
                status: 'unauthenticated',
                identity: null,
                configReady: true,
                initError: null,
              };
            }
          } else {
            this.state = {
              provider: 'firebase',
              status: 'unauthenticated',
              identity: null,
              configReady: true,
              initError: null,
            };
          }
          this.emit();
          settle(this.state);
        })();
      });
    });
  }

  async getAccessToken(forceRefresh = false): Promise<string | null> {
    const currentUser = this.authInstance?.currentUser;
    if (currentUser) {
      const token = await currentUser.getIdToken(forceRefresh);
      if (this.state.identity && this.state.identity.idToken !== token) {
        this.state = {
          ...this.state,
          identity: { ...this.state.identity, idToken: token },
        };
      }
      return token;
    }
    return this.state.identity?.idToken ?? null;
  }

  async signInWithGoogle(): Promise<AuthIdentity> {
    if (!this.bridge || !this.authInstance) {
      await this.initialize();
    }
    if (!this.bridge || !this.authInstance) {
      throw new AuthConfigurationError(
        this.state.initError ?? 'Firebase Auth could not be initialized.',
      );
    }

    try {
      const user = await this.bridge.signInWithGooglePopup(this.authInstance);
      const identity = await this.toIdentity(user, true);
      this.state = {
        provider: 'firebase',
        status: 'authenticated',
        identity,
        configReady: true,
        initError: null,
      };
      this.emit();
      return identity;
    } catch (err) {
      const code = getFirebaseErrorCode(err);
      if (
        code === 'auth/popup-blocked' ||
        code === 'auth/operation-not-supported-in-this-environment'
      ) {
        await this.bridge.signInWithGoogleRedirect(this.authInstance);
        throw new AuthCancelledError('Redirecting to Google Sign-In…');
      }
      if (code === 'auth/popup-closed-by-user' || code === 'auth/cancelled-popup-request') {
        throw new AuthCancelledError('Google Sign-In popup was closed.');
      }
      throw err;
    }
  }

  async signOut(): Promise<void> {
    if (this.bridge && this.authInstance) {
      await this.bridge.signOut(this.authInstance);
    }
    this.state = {
      provider: 'firebase',
      status: 'unauthenticated',
      identity: null,
      configReady: true,
      initError: null,
    };
    this.emit();
  }
}

export class RuntimeAuthAdapter implements AuthPort {
  private readonly configLoader: () => Promise<RuntimeAuthConfig>;
  private readonly firebaseClientFactory: (config: FirebaseWebConfig) => AuthPort;
  private readonly devClient: DevAuthClient;
  private readonly listeners = new Set<(state: AuthState) => void>();
  private activeClient: AuthPort;
  private delegateUnsubscribe: (() => void) | null = null;
  private initPromise: Promise<AuthState> | null = null;
  private state: AuthState;

  constructor(options?: {
    devEmail?: string;
    configLoader?: () => Promise<RuntimeAuthConfig>;
    firebaseClientFactory?: (config: FirebaseWebConfig) => AuthPort;
  }) {
    this.devClient = new DevAuthClient(options?.devEmail ?? DEFAULT_DEV_EMAIL);
    this.configLoader = options?.configLoader ?? (() => fetchRuntimeAuthConfig());
    this.firebaseClientFactory =
      options?.firebaseClientFactory ?? ((cfg) => new FirebaseAuthClient(cfg));
    this.activeClient = this.devClient;
    this.state = this.devClient.getState();
  }

  get provider(): AuthProviderMode {
    return this.state.provider;
  }

  private emit(): void {
    for (const listener of this.listeners) {
      listener(this.state);
    }
  }

  private attachDelegate(client: AuthPort): void {
    this.delegateUnsubscribe?.();
    this.activeClient = client;
    this.state = client.getState();
    this.delegateUnsubscribe = client.subscribe((nextState) => {
      this.state = nextState;
      this.emit();
    });
  }

  getState(): AuthState {
    return this.state;
  }

  subscribe(listener: (state: AuthState) => void): () => void {
    this.listeners.add(listener);
    return () => {
      this.listeners.delete(listener);
    };
  }

  async initialize(): Promise<AuthState> {
    if (this.initPromise) {
      return this.initPromise;
    }
    this.initPromise = this.performInitialize();
    return this.initPromise;
  }

  private async performInitialize(): Promise<AuthState> {
    const runtimeConfig = await this.configLoader();
    if (runtimeConfig.authProvider !== 'firebase') {
      this.attachDelegate(this.devClient);
      this.state = await this.devClient.initialize();
      this.emit();
      return this.state;
    }

    if (!runtimeConfig.firebaseConfig) {
      this.delegateUnsubscribe?.();
      this.state = {
        provider: 'firebase',
        status: 'unauthenticated',
        identity: null,
        configReady: false,
      };
      this.emit();
      return this.state;
    }

    const fbClient = this.firebaseClientFactory(runtimeConfig.firebaseConfig);
    this.attachDelegate(fbClient);
    this.emit();
    try {
      this.state = await fbClient.initialize();
    } catch (err) {
      // Refs #26: Guarantee recovery out of 'loading' state if delegate initialization rejects.
      console.error('[JodaChess Auth] RuntimeAuthAdapter firebase init error:', err);
      this.initPromise = null;
      this.state = {
        provider: 'firebase',
        status: 'unauthenticated',
        identity: null,
        configReady: true,
        initError: formatErrorMessage(err),
      };
    }
    this.emit();
    return this.state;
  }

  async getAccessToken(forceRefresh = false): Promise<string | null> {
    if (this.state.provider === 'firebase' && !this.state.configReady) {
      return null;
    }
    return this.activeClient.getAccessToken(forceRefresh);
  }

  async signInWithGoogle(): Promise<AuthIdentity> {
    if (this.state.provider === 'firebase' && !this.state.configReady) {
      throw new AuthConfigurationError(
        'Firebase Web App config is missing (FIREBASE_WEB_API_KEY / FIREBASE_PROJECT_ID).',
      );
    }
    return this.activeClient.signInWithGoogle();
  }

  async signOut(): Promise<void> {
    if (this.state.provider === 'firebase' && !this.state.configReady) {
      return;
    }
    await this.activeClient.signOut();
  }
}

export const defaultAuthAdapter = new RuntimeAuthAdapter();
