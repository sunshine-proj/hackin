import { Link } from "react-router";
import { fetchInstances, fetchProgress, fetchScore } from "../api";
import { LoadError } from "../ui";
import { useLoad } from "../useLoad";

async function fetchDashboard() {
  const [score, progress, instances] = await Promise.all([
    fetchScore(),
    fetchProgress(),
    fetchInstances(),
  ]);
  return { score, progress, instances };
}

export function ProgressPage() {
  const [state, reload] = useLoad(fetchDashboard);

  return (
    <>
      <h1>Your progress</h1>
      {state.kind === "loading" && <p role="status">Loading your progress…</p>}
      {state.kind === "error" && <LoadError message={state.message} onRetry={reload} />}
      {state.kind === "loaded" && <Dashboard {...state.data} />}
    </>
  );
}

function Dashboard({ score, progress, instances }: Awaited<ReturnType<typeof fetchDashboard>>) {
  return (
    <>
      <dl className="totals">
        <div>
          <dt>Total points</dt>
          <dd>{score.total}</dd>
        </div>
        <div>
          <dt>Completed challenges</dt>
          <dd>{score.completed_challenges}</dd>
        </div>
      </dl>

      <h2>Active lab</h2>
      {instances.length === 0 ? (
        <p>None.</p>
      ) : (
        <ul>
          {instances.map((instance) => (
            <li key={instance.id}>
              <Link to={`/challenges/${instance.challenge_id}`}>{instance.challenge_name}</Link>:{" "}
              {instance.state}
            </li>
          ))}
        </ul>
      )}

      <h2>Challenges</h2>
      {progress.length === 0 ? (
        <p>
          You have not completed any objectives yet. <Link to="/">Choose a challenge</Link>
        </p>
      ) : (
        <table>
          <thead>
            <tr>
              <th scope="col">Challenge</th>
              <th scope="col">Objectives</th>
              <th scope="col">Points</th>
              <th scope="col">Status</th>
            </tr>
          </thead>
          <tbody>
            {progress.map((item) => (
              <tr key={item.challenge_id}>
                <th scope="row">
                  <Link to={`/challenges/${item.challenge_id}`}>{item.name}</Link>
                </th>
                <td>
                  {item.objectives_completed} of {item.objectives_total}
                </td>
                <td>
                  {item.score} of {item.points}
                </td>
                <td>{item.completed ? "Completed" : "In progress"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
