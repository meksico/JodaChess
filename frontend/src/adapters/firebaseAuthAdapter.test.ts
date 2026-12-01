import { describe, expect, it, vi } from 'vitest';
import {
  DevAuthClient,
  FirebaseAuthClient,
  RuntimeAuthAdapter,
  fetchRuntimeAuthConfig,
  type FirebaseAuthInstanceLike,
  type FirebaseSdkBridge,
  type FirebaseUserLike,
} from './firebaseAuthAdapter';
import { HttpApiAdapter } from './httpApiAdapter';
import { AuthForbiddenError, AuthUnauthorizedError } from '../ports/apiPort';
import {
  AuthCancelledError,
  AuthConfigurationError,
  type FirebaseWebConfig,
} from '../ports/authPort';

const SAMPLE_FIREBASE_CONFIG: FirebaseWebConfig = {
  apiKey: 'demo-public-web-key',
  authDomain: 'jodachess-poc.firebaseapp.com',
  projectId: 'jodachess-poc',
  appId: '1:999:web:abc',
};

function createFakeFirebaseBridge(initialUser: FirebaseUserLike | null = null) {
  let listener: ((user: FirebaseUserLike | null) => void) | null = null;
  const authInstance: FirebaseAuthInstanceLike = { currentUser: initialUser };

  const bridge: FirebaseSdkBridge = {
    initAuth: vi.fn(async () => authInstance),
    onIdTokenChanged: vi.fn((_auth, cb) => {
      listener = cb;
      cb(authInstance.currentUser);
      return () => {
        listener = null;
      };
    }),
    getRedirectResult: vi.fn(async () => null),
    signInWithGooglePopup: vi.fn(async () => {
      const signedInUser: FirebaseUserLike = {
        uid: 'fb-popup-uid',
        email: 'oleksandr@gmail.com',
        displayName: 'Oleksandr Player',
        getIdToken: vi.fn(async (forceRefresh?: boolean) =>
          forceRefresh ? 'fresh-google-jwt' : 'cached-google-jwt',
        ),
      };
      authInstance.currentUser = signedInUser;
      listener?.(signedInUser);
      return signedInUser;
    }),
    signInWithGoogleRedirect: vi.fn(async () => undefined),
    signOut: vi.fn(async () => {
      authInstance.currentUser = null;
      listener?.(null);
    }),
  };

  return { bridge, authInstance };
}

describe('Firebase Auth & RuntimeAuthAdapter', () => {
  it('fetches runtime auth config from /api/auth/config and falls back to dev offline', async () => {
    const firebaseFetch = vi.fn(
      async () =>
        new Response(
          JSON.stringify({
            authProvider: 'firebase',
            firebaseConfig: SAMPLE_FIREBASE_CONFIG,
          }),
          { status: 200, headers: { 'Content-Type': 'application/json' } },
        ),
    ) as unknown as typeof fetch;

    const fbResult = await fetchRuntimeAuthConfig(firebaseFetch);
    expect(fbResult.authProvider).toBe('firebase');
    expect(fbResult.firebaseConfig).toEqual(SAMPLE_FIREBASE_CONFIG);

    const offlineFetch = vi.fn(async () => {
      throw new Error('network down');
    }) as unknown as typeof fetch;

    const offlineResult = await fetchRuntimeAuthConfig(offlineFetch);
    expect(offlineResult).toEqual({ authProvider: 'dev', firebaseConfig: null });
  });

  it('handles FirebaseAuthClient initialization, popup sign-in, token refresh, and sign-out', async () => {
    const { bridge } = createFakeFirebaseBridge(null);
    const client = new FirebaseAuthClient(SAMPLE_FIREBASE_CONFIG, async () => bridge);

    const initial = await client.initialize();
    expect(initial.provider).toBe('firebase');
    expect(initial.status).toBe('unauthenticated');
    expect(await client.getAccessToken()).toBeNull();

    const identity = await client.signInWithGoogle();
    expect(identity.uid).toBe('fb-popup-uid');
    expect(identity.email).toBe('oleksandr@gmail.com');
    expect(identity.idToken).toBe('fresh-google-jwt');
    expect(client.getState().status).toBe('authenticated');
    expect(await client.getAccessToken(false)).toBe('cached-google-jwt');
    expect(await client.getAccessToken(true)).toBe('fresh-google-jwt');

    await client.signOut();
    expect(client.getState().status).toBe('unauthenticated');
    expect(client.getState().identity).toBeNull();
  });

  it('falls back to signInWithGoogleRedirect when popup is blocked and surfaces cancel errors', async () => {
    const { bridge } = createFakeFirebaseBridge(null);
    vi.mocked(bridge.signInWithGooglePopup).mockRejectedValueOnce({
      code: 'auth/popup-blocked',
    });

    const client = new FirebaseAuthClient(SAMPLE_FIREBASE_CONFIG, async () => bridge);
    await client.initialize();

    await expect(client.signInWithGoogle()).rejects.toBeInstanceOf(AuthCancelledError);
    expect(bridge.signInWithGoogleRedirect).toHaveBeenCalledTimes(1);

    vi.mocked(bridge.signInWithGooglePopup).mockRejectedValueOnce({
      code: 'auth/popup-closed-by-user',
    });
    await expect(client.signInWithGoogle()).rejects.toBeInstanceOf(AuthCancelledError);
  });

  it('RuntimeAuthAdapter marks configReady=false when firebase provider lacks web config', async () => {
    const adapter = new RuntimeAuthAdapter({
      configLoader: async () => ({
        authProvider: 'firebase',
        firebaseConfig: null,
      }),
    });

    const state = await adapter.initialize();
    expect(state.provider).toBe('firebase');
    expect(state.status).toBe('unauthenticated');
    expect(state.configReady).toBe(false);
    expect(await adapter.getAccessToken()).toBeNull();
    await expect(adapter.signInWithGoogle()).rejects.toBeInstanceOf(AuthConfigurationError);
  });

  it('HttpApiAdapter attaches Firebase Bearer token, retries once on 401, and maps 403', async () => {
    const { bridge } = createFakeFirebaseBridge({
      uid: 'fb-1',
      email: 'alice@gmail.com',
      displayName: 'Alice',
      getIdToken: vi.fn(async (forceRefresh?: boolean) =>
        forceRefresh ? 'refreshed-jwt-token' : 'stale-jwt-token',
      ),
    });
    const auth = new FirebaseAuthClient(SAMPLE_FIREBASE_CONFIG, async () => bridge);
    await auth.initialize();

    const api = new HttpApiAdapter('unused@local', auth);
    const fetchSpy = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(new Response(JSON.stringify({ error: 'AuthError' }), { status: 401 }))
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            uid: 'fb-1',
            email: 'alice@gmail.com',
            displayName: 'Alice',
            isAdmin: false,
          }),
          { status: 200, headers: { 'Content-Type': 'application/json' } },
        ),
      );

    const profile = await api.getMe();
    expect(profile.email).toBe('alice@gmail.com');
    expect(fetchSpy).toHaveBeenCalledTimes(2);
    const firstAuthHeader = (fetchSpy.mock.calls[0]?.[1]?.headers as Record<string, string>)
      ?.Authorization;
    const secondAuthHeader = (fetchSpy.mock.calls[1]?.[1]?.headers as Record<string, string>)
      ?.Authorization;
    expect(firstAuthHeader).toBe('Bearer stale-jwt-token');
    expect(secondAuthHeader).toBe('Bearer refreshed-jwt-token');

    fetchSpy.mockResolvedValueOnce(
      new Response(JSON.stringify({ detail: 'Not in ALLOWED_EMAILS' }), { status: 403 }),
    );
    await expect(api.getMe()).rejects.toBeInstanceOf(AuthForbiddenError);

    fetchSpy
      .mockResolvedValueOnce(new Response(JSON.stringify({ error: 'AuthError' }), { status: 401 }))
      .mockResolvedValueOnce(new Response(JSON.stringify({ error: 'AuthError' }), { status: 401 }));
    await expect(api.getMe()).rejects.toBeInstanceOf(AuthUnauthorizedError);

    fetchSpy.mockRestore();
  });

  it('recovers out of loading state with initError when Firebase SDK initAuth fails (Refs #26)', async () => {
    const errorSpy = vi.spyOn(console, 'error').mockImplementation(() => undefined);
    const { bridge } = createFakeFirebaseBridge(null);
    vi.mocked(bridge.initAuth).mockRejectedValueOnce(
      new Error('Component auth has not been registered yet'),
    );

    const client = new FirebaseAuthClient(SAMPLE_FIREBASE_CONFIG, async () => bridge, 50);
    const failedState = await client.initialize();
    expect(failedState.provider).toBe('firebase');
    expect(failedState.status).toBe('unauthenticated');
    expect(failedState.initError).toContain('Component auth has not been registered yet');
    expect(errorSpy).toHaveBeenCalled();

    // Retry succeeds cleanly once initAuth recovers
    const recoveredState = await client.initialize();
    expect(recoveredState.status).toBe('unauthenticated');
    expect(recoveredState.initError).toBeNull();
    errorSpy.mockRestore();
  });

  it('unlocks sign-in button if Firebase initial session restore times out (Refs #26)', async () => {
    const warnSpy = vi.spyOn(console, 'warn').mockImplementation(() => undefined);
    const { bridge } = createFakeFirebaseBridge(null);
    vi.mocked(bridge.onIdTokenChanged).mockImplementation(() => () => undefined);

    const client = new FirebaseAuthClient(SAMPLE_FIREBASE_CONFIG, async () => bridge, 25);
    const timedOutState = await client.initialize();
    expect(timedOutState.provider).toBe('firebase');
    expect(timedOutState.status).toBe('unauthenticated');
    expect(timedOutState.initError).toBeNull();
    expect(warnSpy).toHaveBeenCalled();
    warnSpy.mockRestore();
  });

  it('DevAuthClient stays offline-ready for local development', async () => {
    const dev = new DevAuthClient('tester@jodachess.local');
    const state = await dev.initialize();
    expect(state.provider).toBe('dev');
    expect(state.status).toBe('authenticated');
    expect(await dev.getAccessToken()).toBe('dev:tester@jodachess.local');

    await dev.signOut();
    expect(dev.getState().status).toBe('unauthenticated');
  });
});
