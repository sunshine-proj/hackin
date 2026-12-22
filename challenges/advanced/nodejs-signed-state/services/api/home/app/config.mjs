// A real service reads its secrets from outside the code.
export const STATE_SECRET = "lab-state-secret";

// How long a state may be used, from the moment it was made.
export const MAX_AGE_SECONDS = 15 * 60;
