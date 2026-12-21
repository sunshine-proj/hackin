import { createServer } from "node:http";
import { products } from "./products.mjs";
import { validateOrder } from "./validate.mjs";

async function readBody(request) {
  let body = "";
  for await (const chunk of request) body += chunk;
  return body;
}

function send(response, status, content) {
  response.writeHead(status, { "Content-Type": "application/json" });
  response.end(JSON.stringify(content));
}

const server = createServer(async (request, response) => {
  try {
    const order = JSON.parse(await readBody(request));
    const problem = validateOrder(order);
    if (problem) {
      send(response, 400, { error: problem });
    } else {
      send(response, 201, { total: products[order.product] * order.quantity });
    }
  } catch (error) {
    // Handy during development
    send(response, 500, { error: "The order could not be processed", details: error.stack });
  }
});

server.listen(Number(process.env.PORT ?? 8080), "127.0.0.1");
