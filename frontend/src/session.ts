import { createContext } from "react";

export const SessionContext = createContext<{ onExpired: () => void }>({ onExpired: () => {} });
