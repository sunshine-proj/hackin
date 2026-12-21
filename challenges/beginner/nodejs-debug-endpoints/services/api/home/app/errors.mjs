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

/** Return the status and the content for an error. */
export function answerError(error) {
  if (error instanceof RequestError) return [error.status, { error: error.message }];
  console.error(error);
  return [500, { error: error.message, details: error.stack }];
}
