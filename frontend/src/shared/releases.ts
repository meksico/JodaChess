import type { CurriculumReleaseTag } from './types';

export const DEFAULT_ACTIVE_PLAYABLE_RELEASES: readonly CurriculumReleaseTag[] = [
  'v0.2.0',
  'v0.3.0',
  'v0.4.0',
];

export function isReleasePlayable(
  release: CurriculumReleaseTag,
  activeReleases: readonly CurriculumReleaseTag[] = DEFAULT_ACTIVE_PLAYABLE_RELEASES,
): boolean {
  return activeReleases.includes(release);
}
