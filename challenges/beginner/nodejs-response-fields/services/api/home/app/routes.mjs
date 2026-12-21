import { parcels, users } from "./data.mjs";
import { sendError } from "./errors.mjs";

const signedIn = (user) => user ?? sendError(401, "Sign in first");

/** GET /me: the user's own profile */
function readProfile(user) {
  return signedIn(user);
}

/** PATCH /me with {"displayName": "..."} */
function changeProfile(user, { displayName }) {
  signedIn(user);
  if (typeof displayName !== "string" || !displayName.trim()) sendError(400, "Choose a name");
  user.displayName = displayName;
  return user;
}

/** GET /users: all users, for the page on which people find each other */
function listUsers(user) {
  signedIn(user);
  return users;
}

/** GET /parcels: the user's own parcels */
function listParcels(user) {
  const { id } = signedIn(user);
  return parcels.filter((parcel) => parcel.owner === id);
}

const routes = {
  "GET /me": readProfile,
  "PATCH /me": changeProfile,
  "GET /users": listUsers,
  "GET /parcels": listParcels,
};

/** Return the function for a request. */
export function findRoute(method, path) {
  return routes[`${method} ${path}`] ?? (() => sendError(404, "Not found"));
}
