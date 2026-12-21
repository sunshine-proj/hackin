import { type FormEvent, useContext, useId, useState } from "react";
import {
  ApiError,
  type ChallengeDetail,
  type Hint,
  type Instance,
  type Objective,
  revealHint,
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
      {!runningId && !allDone && <p>Start the lab to submit flags.</p>}
      <List className="objectives">
        {challenge.objectives.map((objective) => (
          <li key={objective.id}>
            <strong>{objective.title}</strong> ({objective.points} points
            {objective.required ? "" : ", optional"})
            {objective.completed && <strong className="done"> ✓ Completed</strong>}
            <br />
            {objective.description}
            {objective.blocked_by && <p>Complete “{objective.blocked_by}” first.</p>}
            <FlagForm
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

interface FlagFormProps {
  objective: Objective;
  /** Null when no flag can be submitted for this objective now. */
  instanceId: string | null;
  onProgress: () => Promise<void>;
}

function FlagForm({ objective, instanceId, onProgress }: FlagFormProps) {
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const { onExpired } = useContext(SessionContext);
  const inputId = useId();

  async function handleSubmit(event: FormEvent<HTMLFormElement>, instance: string) {
    event.preventDefault();
    const flag = String(new FormData(event.currentTarget).get("flag"));
    setBusy(true);
    setMessage("");
    try {
      const result = await submitFlag(instance, objective.id, flag);
      if (result.correct) {
        setMessage(`Correct! You earned ${result.points_awarded} points.`);
        await onProgress();
      } else {
        setMessage("That is not the right flag. Try again.");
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
      {instanceId && (
        <form className="flag" onSubmit={(event) => void handleSubmit(event, instanceId)}>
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
      )}
      <p role="status">{message}</p>
    </>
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
