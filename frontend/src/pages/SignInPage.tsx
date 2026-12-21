import { type FormEvent, useState } from "react";
import { ApiError, signIn, type User } from "../api";

interface Props {
  notice: string;
  onSignedIn: (user: User) => void;
}

export function SignInPage({ notice, onSignedIn }: Props) {
  const [message, setMessage] = useState(notice);
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    setMessage("");
    try {
      onSignedIn(await signIn(String(form.get("username")), String(form.get("password"))));
    } catch (error) {
      setMessage(error instanceof ApiError ? error.message : "The API could not be reached.");
      setBusy(false);
    }
  }

  return (
    <main className="narrow">
      <h1>Sign in to Hackin</h1>
      <form onSubmit={(event) => void handleSubmit(event)}>
        <label>
          Username
          <input name="username" autoComplete="username" maxLength={32} required />
        </label>
        <label>
          Password
          <input
            name="password"
            type="password"
            autoComplete="current-password"
            maxLength={256}
            required
          />
        </label>
        <button type="submit" disabled={busy}>
          {busy ? "Signing in…" : "Sign in"}
        </button>
      </form>
      <p role="alert">{message}</p>
    </main>
  );
}
