export type AuthProviderMode = 'dev' | 'firebase';

export interface FirebaseWebConfig {
  apiKey: string;
  authDomain: string;
  projectId: string;
  appId?: string | null;
}

export interface RuntimeAuthConfig {
  authProvider: AuthProviderMode;
  firebaseConfig: FirebaseWebConfig | null;
}

export interface AuthIdentity {
  uid: string;
  email: string;
  displayName: string;
  idToken: string;
}

export type AuthStatus = 'loading' | 'authenticated' | 'unauthenticated';

export interface AuthState {
  provider: AuthProviderMode;
  status: AuthStatus;
  identity: AuthIdentity | null;
  configReady: boolean;
  initError?: string | null;
}

export class AuthCancelledError extends Error {
  constructor(message = 'Google Sign-In was cancelled.') {
    super(message);
    this.name = 'AuthCancelledError';
  }
}

export class AuthConfigurationError extends Error {
  constructor(message = 'Firebase Google Sign-In is not configured.') {
    super(message);
    this.name = 'AuthConfigurationError';
  }
}

export interface AuthPort {
  readonly provider: AuthProviderMode;
  getState(): AuthState;
  subscribe(listener: (state: AuthState) => void): () => void;
  initialize(): Promise<AuthState>;
  getAccessToken(forceRefresh?: boolean): Promise<string | null>;
  signInWithGoogle(): Promise<AuthIdentity>;
  signOut(): Promise<void>;
}
