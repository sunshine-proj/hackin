import { fetchLeaderboard } from "../api";
import { LoadError } from "../ui";
import { useLoad } from "../useLoad";

export function LeaderboardPage() {
  const [state, reload] = useLoad(fetchLeaderboard);

  return (
    <>
      <h1>Leaderboard</h1>
      {state.kind === "loading" && <p role="status">Loading the leaderboard…</p>}
      {state.kind === "error" && <LoadError message={state.message} onRetry={reload} />}
      {state.kind === "loaded" &&
        (state.data.length === 0 ? (
          <p>Nobody has earned points yet. Be the first!</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th scope="col">Place</th>
                <th scope="col">Player</th>
                <th scope="col">Title</th>
                <th scope="col">Completed</th>
                <th scope="col">Points</th>
              </tr>
            </thead>
            <tbody>
              {state.data.map((entry) => (
                <tr key={entry.username}>
                  <td>{entry.place}</td>
                  <th scope="row">
                    {entry.username}
                    {entry.is_you && " (you)"}
                  </th>
                  <td>{entry.title}</td>
                  <td>{entry.completed_challenges}</td>
                  <td>{entry.total}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ))}
    </>
  );
}
