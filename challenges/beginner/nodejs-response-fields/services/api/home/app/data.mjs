// The complete records, as they are in the database. This file needs no change.
export const users = [
  {
    id: 1,
    name: "lena",
    displayName: "Lena",
    email: "lena@mail.example",
    passwordHash: "example-hash-1",
    riskScore: 12,
  },
  {
    id: 2,
    name: "omar",
    displayName: "Omar",
    email: "omar@mail.example",
    passwordHash: "example-hash-2",
    riskScore: 71,
  },
];

export const parcels = [
  { id: 1001, owner: 1, content: "Teapot", state: "on its way", staffNote: "Customer complains a lot" },
  { id: 1002, owner: 2, content: "Lamp", state: "delivered", staffNote: "Left with a neighbour" },
];
