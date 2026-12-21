// Receives requests, finds the user, and calls the functions in routes.mjs.
import { createServer } from "node:http";
import { users } from "./data.mjs";
import { answerError } from "./errors.mjs";
import { findRoute } from "./routes.mjs";

function findUser(request) {
  const name = /^Bearer ([a-z]+)-token$/.exec(request.headers.authorization ?? "")?.[1];
  return users.find((user) => user.name === name);
}

async function readContent(request) {
  let body = "";
  for await (const chunk of request) body += chunk;
  return body ? JSON.parse(body) : {};
}

const server = createServer(async (request, response) => {
  let status = 200;
  let content;
  try {
    const run = findRoute(request.method, request.url);
    content = await run(findUser(request), await readContent(request));
  } catch (error) {
    [status, content] = answerError(error);
  }
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(content));
});

server.listen(Number(process.env.PORT ?? 8080), "127.0.0.1");
