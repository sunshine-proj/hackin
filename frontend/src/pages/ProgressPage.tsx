import { Link } from "react-router";
import {
  type Achievements,
  fetchAchievements,
  fetchInstances,
  fetchProgress,
  fetchScore,
} from "../api";
import { LoadError } from "../ui";
import { useLoad } from "../useLoad";

async function fetchDashboard() {
  const [score, progress, instances, achievements] = await Promise.all([
    fetchScore(),
    fetchProgress(),
    fetchInstances(),
    fetchAchievements(),
  ]);
  return { score, progress, instances, achievements };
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

type DashboardProps = Awaited<ReturnType<typeof fetchDashboard>>;

function Dashboard({ score, progress, instances, achievements }: DashboardProps) {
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
        <div>
          <dt>Title</dt>
          <dd>{achievements.title}</dd>
        </div>
        <div>
          <dt>Days in a row</dt>
          <dd>{achievements.current_streak}</dd>
        </div>
      </dl>
      {achievements.next_title && (
        <p>
          {achievements.points_to_next} more points to become {achievements.next_title}.
        </p>
      )}

      <h2>Active labs</h2>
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

      <h2>Badges</h2>
      <Badges achievements={achievements} />
    </>
  );
}

function Badges({ achievements }: { achievements: Achievements }) {
  return (
    <ul className="badges">
      {achievements.badges.map((badge) => (
        <li key={badge.id}>
          <strong>{badge.name}</strong>
          <br />
          {badge.description}
          <br />
          {badge.earned ? "✓ Earned" : "Not earned yet"}
        </li>
      ))}
    </ul>
  );
}
