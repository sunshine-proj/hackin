import { documents, users } from "./data.mjs";
import { sendError } from "./errors.mjs";

// In every function, "user" is the user who has signed in.

/** GET /documents/{id} */
export function readDocument(user, id) {
  const document = documents[id];
  if (!document) sendError(404, "Not found");
  return document;
}

/** PUT /documents/{id} with {"text": "..."} */
export function changeDocument(user, id, changes) {
  const document = documents[id];
  if (!document) sendError(404, "Not found");
  document.text = String(changes.text);
  return document;
}

/** GET /me */
export function readProfile(user) {
  return user;
}

/** PATCH /me with {"displayName": "..."} */
export function changeProfile(user, changes) {
  return Object.assign(user, changes);
}

/** GET /admin/users */
export function listUsers(user) {
  return Object.values(users);
}
