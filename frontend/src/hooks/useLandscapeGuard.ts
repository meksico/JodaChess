import { useEffect, useState } from 'react';

const MAX_GUARD_WIDTH = 900;

export function isPortraitViewport(width: number, height: number): boolean {
  return width <= MAX_GUARD_WIDTH && height > width;
}

export function useLandscapeGuard(): boolean {
  const [isPortraitBlocked, setIsPortraitBlocked] = useState<boolean>(() =>
    isPortraitViewport(window.innerWidth, window.innerHeight),
  );

  useEffect(() => {
    const syncOrientation = () => {
      setIsPortraitBlocked(isPortraitViewport(window.innerWidth, window.innerHeight));
    };

    syncOrientation();
    window.addEventListener('resize', syncOrientation);
    window.addEventListener('orientationchange', syncOrientation);

    const mediaQuery =
      typeof window.matchMedia === 'function'
        ? window.matchMedia(`(orientation: portrait) and (max-width: ${MAX_GUARD_WIDTH}px)`)
        : null;

    if (mediaQuery) {
      mediaQuery.addEventListener('change', syncOrientation);
    }

    return () => {
      window.removeEventListener('resize', syncOrientation);
      window.removeEventListener('orientationchange', syncOrientation);
      if (mediaQuery) {
        mediaQuery.removeEventListener('change', syncOrientation);
      }
    };
  }, []);

  return isPortraitBlocked;
}
