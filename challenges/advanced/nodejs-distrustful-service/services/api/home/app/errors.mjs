export class RequestError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

/** End the request with an error. Nothing after a call of this function runs. */
export function sendError(status, message) {
  throw new RequestError(status, message);
}
