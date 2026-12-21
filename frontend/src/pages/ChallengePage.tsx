import { useCallback } from "react";
import Markdown from "react-markdown";
import { Link, useParams } from "react-router";
import { type ChallengeDetail, fetchChallenge } from "../api";
import { LabPanel } from "../LabPanel";
import { LoadError, label } from "../ui";
import { useLoad } from "../useLoad";

export function ChallengePage() {
  const { id = "" } = useParams();
  const load = useCallback(() => fetchChallenge(id), [id]);
  const [state, reload] = useLoad(load);

  return (
    <>
      <p>
        <Link to="/">All challenges</Link>
      </p>
      {state.kind === "loading" && <p role="status">Loading challenge…</p>}
      {state.kind === "error" &&
        (state.status === 404 ? (
          <h1>Challenge not found</h1>
        ) : (
          <LoadError message={state.message} onRetry={reload} />
        ))}
      {state.kind === "loaded" && <Detail challenge={state.data} />}
    </>
  );
}

function Detail({ challenge }: { challenge: ChallengeDetail }) {
  const ObjectiveList = challenge.objectives_ordered ? "ol" : "ul";
  return (
    <article>
      <h1>{challenge.name}</h1>
      <p className="meta">
        {label(challenge.category)} · {label(challenge.difficulty)} · {challenge.points} points ·
        about {challenge.estimated_minutes} min
      </p>
      <p>{challenge.description}</p>

      <LabPanel key={challenge.id} challengeId={challenge.id} />

      <h2>What you will learn</h2>
      <TextList items={challenge.learning_objectives} />

      <h2>Prerequisites</h2>
      {challenge.prerequisites.length > 0 ? (
        <TextList items={challenge.prerequisites} />
      ) : (
        <p>None.</p>
      )}

      <h2>Objectives</h2>
      {challenge.objectives_ordered && <p>Complete these in order.</p>}
      <ObjectiveList>
        {challenge.objectives.map((objective) => (
          <li key={objective.id}>
            <strong>{objective.title}</strong> ({objective.points} points
            {objective.required ? "" : ", optional"})<br />
            {objective.description}
          </li>
        ))}
      </ObjectiveList>

      {challenge.hints.length > 0 && (
        <>
          <h2>Hints</h2>
          <ul>
            {challenge.hints.map((hint, index) => (
              <li key={hint.id}>
                Hint {index + 1}: costs {hint.cost} points
              </li>
            ))}
          </ul>
        </>
      )}

      <h2>Guide</h2>
      {/* react-markdown drops raw HTML and unsafe link targets; do not add rehype-raw. */}
      <section className="guide">
        <Markdown disallowedElements={["img"]}>{challenge.guide}</Markdown>
      </section>
    </article>
  );
}

function TextList({ items }: { items: string[] }) {
  return (
    <ul>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}
