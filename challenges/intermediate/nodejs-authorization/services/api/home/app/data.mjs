export const users = {
  ada: { id: "ada", displayName: "Ada", role: "user" },
  ben: { id: "ben", displayName: "Ben", role: "user" },
  cleo: { id: "cleo", displayName: "Cleo", role: "user" },
  root: { id: "root", displayName: "Administrator", role: "admin" },
};

export const documents = {
  1: { id: 1, owner: "ada", sharedWith: ["ben"], text: "The plan for spring" },
  2: { id: 2, owner: "cleo", sharedWith: [], text: "The salary list" },
};
