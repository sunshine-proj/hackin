import { type FormEvent, useContext, useId, useState } from "react";
import {
  ApiError,
  type ChallengeDetail,
  checkObjective,
  type Hint,
  type Instance,
  type Objective,
  revealHint,
  type SubmissionResult,
  submitFlag,
} from "./api";
import { SessionContext } from "./session";

interface Props {
  challenge: ChallengeDetail;
  /** The player's lab for this challenge, if any. */
  instance: Instance | null;
  /** Called when progress has changed on the server. */
  onProgress: () => Promise<void>;
}

export function Objectives({ challenge, instance, onProgress }: Props) {
  const List = challenge.objectives_ordered ? "ol" : "ul";
  const runningId = instance?.state === "running" ? instance.id : null;
  const allDone = challenge.objectives.every((objective) => objective.completed);

  return (
    <section aria-labelledby="objectives-heading">
      <h2 id="objectives-heading">Objectives</h2>
      <p role="status">{challenge.completed && "Challenge complete. Well done!"}</p>
      {challenge.objectives_ordered && <p>Complete these in order.</p>}
      {!runningId && !allDone && <p>Start the lab to complete objectives.</p>}
      <List className="objectives">
        {challenge.objectives.map((objective) => (
          <li key={objective.id}>
            <strong>{objective.title}</strong> ({objective.points} points
            {objective.required ? "" : ", bonus"})
            {objective.completed && <strong className="done"> ✓ Completed</strong>}
            <br />
            {objective.description}
            {objective.blocked_by && <p>Complete “{objective.blocked_by}” first.</p>}
            <Answer
              objective={objective}
              instanceId={objective.completed || objective.blocked_by ? null : runningId}
              onProgress={onProgress}
            />
          </li>
        ))}
      </List>
    </section>
  );
}

interface AnswerProps {
  objective: Objective;
  /** Null when the objective cannot be completed now. */
  instanceId: string | null;
  onProgress: () => Promise<void>;
}

/** Lets the player submit a flag, or have the platform inspect the lab. */
function Answer({ objective, instanceId, onProgress }: AnswerProps) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const { onExpired } = useContext(SessionContext);
  const isFlag = objective.type === "flag";

  async function submit(attempt: () => Promise<SubmissionResult>) {
    setBusy(true);
    setMessage("");
    try {
      const result = await attempt();
      if (result.correct) {
        setMessage(`Correct! You earned ${result.points_awarded} points.`);
        await onProgress();
      } else {
        setMessage(
          isFlag ? "That is not the right flag. Try again." : "Not done yet. Keep working on it.",
        );
      }
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) onExpired();
      else setMessage(error instanceof ApiError ? error.message : "The API could not be reached.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      {instanceId && isFlag && (
        <FlagForm
          objective={objective}
          busy={busy}
          onSubmit={(flag) => void submit(() => submitFlag(instanceId, objective.id, flag))}
        />
      )}
      {instanceId && !isFlag && (
        <p>
          <button
            type="button"
            disabled={busy}
            aria-label={`Check my work for “${objective.title}”`}
            onClick={() => void submit(() => checkObjective(instanceId, objective.id))}
          >
            Check my work
          </button>
        </p>
      )}
      <p role="status">{message}</p>
    </>
  );
}

interface FlagFormProps {
  objective: Objective;
  busy: boolean;
  onSubmit: (flag: string) => void;
}

function FlagForm({ objective, busy, onSubmit }: FlagFormProps) {
  const inputId = useId();

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit(String(new FormData(event.currentTarget).get("flag")));
  }

  return (
    <form className="flag" onSubmit={handleSubmit}>
      <label htmlFor={inputId}>Flag for “{objective.title}”</label>
      <div className="actions">
        <input
          id={inputId}
          name="flag"
          placeholder="HACKIN{...}"
          autoComplete="off"
          spellCheck={false}
          maxLength={200}
          required
        />
        <button type="submit" disabled={busy}>
          Submit
        </button>
      </div>
    </form>
  );
}

export function Hints({ challenge, onProgress }: Omit<Props, "instance">) {
  if (challenge.hints.length === 0) return null;
  return (
    <section aria-labelledby="hints-heading">
      <h2 id="hints-heading">Hints</h2>
      <p>Points for a hint are deducted once. Your score for a challenge never drops below zero.</p>
      <ul className="hints">
        {challenge.hints.map((hint, index) => (
          <HintItem
            key={hint.id}
            challenge={challenge}
            hint={hint}
            number={index + 1}
            onProgress={onProgress}
          />
        ))}
      </ul>
    </section>
  );
}

interface HintItemProps {
  challenge: ChallengeDetail;
  hint: Hint;
  number: number;
  onProgress: () => Promise<void>;
}

function HintItem({ challenge, hint, number, onProgress }: HintItemProps) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const { onExpired } = useContext(SessionContext);
  const about = challenge.objectives.find((objective) => objective.id === hint.objective_id);

  async function handleReveal() {
    setBusy(true);
    setMessage("");
    try {
      await revealHint(challenge.id, hint.id);
      await onProgress();
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) onExpired();
      else setMessage(error instanceof ApiError ? error.message : "The API could not be reached.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <li>
      <strong>
        Hint {number}
        {about && ` for “${about.title}”`}
      </strong>
      <div role="status">{hint.text}</div>
      {hint.text === null && (
        <button type="button" disabled={busy} onClick={() => void handleReveal()}>
          Reveal hint {number} ({hint.cost === 0 ? "free" : `costs ${hint.cost} points`})
        </button>
      )}
      {message && <p role="alert">{message}</p>}
    </li>
  );
}
