/**
 * Copy changes into the settings, including nested ones. Everything that is not mentioned
 * stays: {"mail": {"news": false}} does not touch mail.receipts.
 */
export function merge(settings, changes) {
  for (const name in changes) {
    if (typeof changes[name] === "object" && changes[name] !== null) {
      settings[name] ??= {};
      merge(settings[name], changes[name]);
    } else {
      settings[name] = changes[name];
    }
  }
  return settings;
}
