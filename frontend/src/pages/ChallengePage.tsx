import { useCallback, useState } from "react";
import Markdown from "react-markdown";
import { Link, useParams } from "react-router";
import remarkGfm from "remark-gfm";
import { type ChallengeDetail, fetchChallenge, type Instance } from "../api";
import { LabPanel } from "../LabPanel";
import { Hints, Objectives } from "../Objectives";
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
      {state.kind === "loaded" && <Detail key={state.data.id} initial={state.data} />}
    </>
  );
}

function Detail({ initial }: { initial: ChallengeDetail }) {
  const [challenge, setChallenge] = useState(initial);
  const [instance, setInstance] = useState<Instance | null>(null);

  // Updates in place, so that messages and the lab controls stay on screen.
  async function refresh() {
    setChallenge(await fetchChallenge(initial.id));
  }

  return (
    <article>
      <h1>{challenge.name}</h1>
      {!challenge.published && (
        <p>
          <strong>Preview.</strong> Players cannot see this challenge.
        </p>
      )}
      <p className="meta">
        {label(challenge.category)} · {label(challenge.difficulty)} · {challenge.points} points ·
        about {challenge.estimated_minutes} min
      </p>
      <p>{challenge.description}</p>

      {challenge.locked_by !== null ? (
        <p role="status">
          <strong>🔒 Locked.</strong> Complete <strong>{challenge.locked_by}</strong> to open this
          level.
        </p>
      ) : (
        <LabPanel challengeId={challenge.id} onChange={setInstance} />
      )}

      <h2>What you will learn</h2>
      <TextList items={challenge.learning_objectives} />

      <h2>Prerequisites</h2>
      {challenge.prerequisites.length > 0 ? (
        <TextList items={challenge.prerequisites} />
      ) : (
        <p>None.</p>
      )}

      {challenge.locked_by === null && (
        <>
          <Objectives challenge={challenge} instance={instance} onProgress={refresh} />
          <Hints challenge={challenge} onProgress={refresh} />

          <h2>Guide</h2>
          {/* react-markdown drops raw HTML and unsafe link targets; do not add rehype-raw. */}
          <section className="guide">
            <Markdown remarkPlugins={[remarkGfm]} disallowedElements={["img"]}>
              {challenge.guide}
            </Markdown>
          </section>
        </>
      )}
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
