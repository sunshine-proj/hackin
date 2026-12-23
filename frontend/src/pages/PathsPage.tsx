import { Link } from "react-router";
import { fetchPaths, type LearningPath } from "../api";
import { LoadError, label } from "../ui";
import { useLoad } from "../useLoad";

export function PathsPage() {
  const [state, reload] = useLoad(fetchPaths);

  return (
    <>
      <h1>Learning paths</h1>
      {state.kind === "loading" && <p role="status">Loading learning paths…</p>}
      {state.kind === "error" && <LoadError message={state.message} onRetry={reload} />}
      {state.kind === "loaded" &&
        (state.data.length === 0 ? (
          <p>There are no learning paths yet.</p>
        ) : (
          state.data.map((path) => <Path key={path.id} path={path} />)
        ))}
    </>
  );
}

function Path({ path }: { path: LearningPath }) {
  const completed = path.challenges.filter((challenge) => challenge.completed).length;
  const headingId = `path-${path.id}`;
  return (
    <section aria-labelledby={headingId}>
      <h2 id={headingId}>{path.name}</h2>
      <p>{path.description}</p>
      {path.locked && <p>Levels open one at a time. Complete each level to open the next.</p>}
      <p>
        {completed} of {path.challenges.length} completed
      </p>
      <ol>
        {path.challenges.map((challenge) => (
          <li key={challenge.id}>
            <Link to={`/challenges/${challenge.id}`}>{challenge.name}</Link> (
            {label(challenge.difficulty)}, {challenge.points} points)
            {challenge.completed && <strong> ✓ Completed</strong>}
            {challenge.locked_by !== null && <strong> 🔒 Locked</strong>}
          </li>
        ))}
      </ol>
    </section>
  );
}
