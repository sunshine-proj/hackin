import { createServer } from "node:http";
import { users } from "./data.mjs";
import { RequestError, sendError } from "./errors.mjs";
import * as routes from "./routes.mjs";

function findUser(request) {
  const name = /^Bearer ([a-z]+)-token$/.exec(request.headers.authorization ?? "")?.[1];
  if (!name || !Object.hasOwn(users, name)) sendError(401, "Sign in first");
  return users[name];
}

async function readContent(request) {
  let body = "";
  for await (const chunk of request) body += chunk;
  try {
    return Object(JSON.parse(body || "{}"));
  } catch {
    sendError(400, "The content must be JSON");
  }
}

async function handle(request) {
  const user = findUser(request);
  const content = await readContent(request);
  const document = /^\/documents\/(\d+)$/.exec(request.url);
  if (document && request.method === "GET") return routes.readDocument(user, document[1]);
  if (document && request.method === "PUT") {
    return routes.changeDocument(user, document[1], content);
  }
  if (request.url === "/me" && request.method === "GET") return routes.readProfile(user);
  if (request.url === "/me" && request.method === "PATCH") {
    return routes.changeProfile(user, content);
  }
  if (request.url === "/admin/users" && request.method === "GET") return routes.listUsers(user);
  sendError(404, "Not found");
}

const server = createServer(async (request, response) => {
  let status = 200;
  let content;
  try {
    content = await handle(request);
  } catch (error) {
    status = error instanceof RequestError ? error.status : 500;
    content = { error: error instanceof RequestError ? error.message : "Internal error" };
    if (status === 500) console.error(error);
  }
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(content));
});

server.listen(Number(process.env.PORT ?? 8080), "127.0.0.1");
