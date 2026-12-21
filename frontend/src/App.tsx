import { useCallback, useMemo, useState } from "react";
import { NavLink, Route, Routes } from "react-router";
import { fetchSession, signOut, type User } from "./api";
import { AdminPage } from "./pages/AdminPage";
import { CatalogPage } from "./pages/CatalogPage";
import { ChallengePage } from "./pages/ChallengePage";
import { LeaderboardPage } from "./pages/LeaderboardPage";
import { PathsPage } from "./pages/PathsPage";
import { ProgressPage } from "./pages/ProgressPage";
import { SignInPage } from "./pages/SignInPage";
import { StatusPage } from "./pages/StatusPage";
import { SessionContext } from "./session";
import { LoadError } from "./ui";
import { useLoad } from "./useLoad";

export function App() {
  const [session, reload] = useLoad(fetchSession);
  // Undefined until the user signs in or out here; the loaded session applies until then.
  const [changedUser, setUser] = useState<User | null>();
  const [notice, setNotice] = useState("");

  const onExpired = useCallback(() => {
    setUser(null);
    setNotice("Your session has ended. Sign in again.");
  }, []);
  const context = useMemo(() => ({ onExpired }), [onExpired]);

  async function handleSignOut() {
    try {
      await signOut();
      setNotice("");
      setUser(null);
    } catch {
      setNotice("Signing out failed. Try again.");
    }
  }

  if (session.kind === "loading") return <main role="status">Loading…</main>;
  if (session.kind === "error") {
    return (
      <main>
        <h1>Hackin</h1>
        <LoadError message={session.message} onRetry={reload} />
      </main>
    );
  }
  const user = changedUser === undefined ? session.data : changedUser;
  if (!user) {
    return (
      <SignInPage
        notice={notice}
        onSignedIn={(signedIn) => {
          setNotice("");
          setUser(signedIn);
        }}
      />
    );
  }
  return (
    <SessionContext value={context}>
      <header>
        <strong>Hackin</strong>
        <nav aria-label="Main">
          <NavLink to="/" end>
            Challenges
          </NavLink>
          <NavLink to="/paths">Paths</NavLink>
          <NavLink to="/progress">Progress</NavLink>
          <NavLink to="/leaderboard">Leaderboard</NavLink>
          <NavLink to="/status">Status</NavLink>
          {user.role === "admin" && <NavLink to="/admin">Admin</NavLink>}
        </nav>
        <span>{user.username}</span>
        <button type="button" onClick={() => void handleSignOut()}>
          Sign out
        </button>
      </header>
      <main>
        {notice && <p role="alert">{notice}</p>}
        <Routes>
          <Route path="/" element={<CatalogPage />} />
          <Route path="/challenges/:id" element={<ChallengePage />} />
          <Route path="/progress" element={<ProgressPage />} />
          <Route path="/paths" element={<PathsPage />} />
          <Route path="/leaderboard" element={<LeaderboardPage />} />
          <Route path="/admin" element={<AdminPage user={user} />} />
          <Route path="/status" element={<StatusPage />} />
          <Route path="*" element={<h1>Page not found</h1>} />
        </Routes>
      </main>
    </SessionContext>
  );
}
