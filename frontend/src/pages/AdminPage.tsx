import { type FormEvent, type ReactNode, useCallback, useContext, useId, useState } from "react";
import { Link } from "react-router";
import {
  type AdminInstance,
  ApiError,
  changeInstance,
  createUser,
  fetchAdminCatalog,
  fetchAdminInstances,
  fetchAuditEvents,
  fetchInstanceLogs,
  fetchUsers,
  setPassword,
  setPublished,
  setRole,
  type User,
} from "../api";
import { SessionContext } from "../session";
import { LoadError } from "../ui";
import { useLoad } from "../useLoad";

export function AdminPage({ user }: { user: User }) {
  if (user.role !== "admin") return <h1>Only administrators can open this page</h1>;
  return (
    <>
      <h1>Administration</h1>
      <Labs />
      <Challenges />
      <Users currentUser={user.username} />
      <AuditLog />
    </>
  );
}

interface SectionProps<T> {
  title: string;
  load: () => Promise<T>;
  children: (data: T, act: (action: () => Promise<unknown>) => Promise<boolean>) => ReactNode;
}

/** Loads its data, and loads it again after each action. */
function Section<T>({ title, load, children }: SectionProps<T>) {
  const [state, reload] = useLoad(load);
  const [message, setMessage] = useState("");
  const { onExpired } = useContext(SessionContext);

  async function act(action: () => Promise<unknown>): Promise<boolean> {
    setMessage("");
    try {
      await action();
      reload();
      return true;
    } catch (error) {
      if (error instanceof ApiError && error.status === 401) onExpired();
      else setMessage(error instanceof ApiError ? error.message : "The API could not be reached.");
      return false;
    }
  }

  return (
    <section aria-label={title}>
      <h2>{title}</h2>
      <p role="alert">{message}</p>
      {state.kind === "loading" && <p role="status">Loading…</p>}
      {state.kind === "error" && <LoadError message={state.message} onRetry={reload} />}
      {state.kind === "loaded" && children(state.data, act)}
    </section>
  );
}

function formatTime(value: string | null): string {
  if (!value) return "–";
  return new Date(value).toLocaleString([], { dateStyle: "short", timeStyle: "short" });
}

function Labs() {
  const [inspected, setInspected] = useState<string | null>(null);
  return (
    <>
      <Section title="Labs" load={fetchAdminInstances}>
        {(instances, act) =>
          instances.length === 0 ? (
            <p>No labs have been started yet.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th scope="col">Player</th>
                  <th scope="col">Challenge</th>
                  <th scope="col">State</th>
                  <th scope="col">Started</th>
                  <th scope="col">Ends</th>
                  <th scope="col">Actions</th>
                </tr>
              </thead>
              <tbody>
                {instances.map((instance) => (
                  <tr key={instance.id}>
                    <th scope="row">{instance.username}</th>
                    <td>{instance.challenge_name}</td>
                    <td>
                      {instance.state}
                      {instance.error && ` (${instance.error})`}
                    </td>
                    <td>{formatTime(instance.created_at)}</td>
                    <td>{formatTime(instance.ended_at ?? instance.expires_at)}</td>
                    <td>
                      {instance.active && (
                        <LabActions
                          instance={instance}
                          onInspect={() => setInspected(instance.id)}
                          onStop={() => act(() => changeInstance(instance.id, "stop"))}
                        />
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )
        }
      </Section>
      {inspected && <Logs key={inspected} instanceId={inspected} />}
    </>
  );
}

interface LabActionsProps {
  instance: AdminInstance;
  onInspect: () => void;
  onStop: () => Promise<boolean>;
}

function LabActions({ instance, onInspect, onStop }: LabActionsProps) {
  const lab = `the lab of ${instance.username}`;
  return (
    <div className="actions">
      <button type="button" aria-label={`Show output of ${lab}`} onClick={onInspect}>
        Output
      </button>
      <button type="button" aria-label={`Stop ${lab}`} onClick={() => void onStop()}>
        Stop
      </button>
    </div>
  );
}

function Logs({ instanceId }: { instanceId: string }) {
  const load = useCallback(() => fetchInstanceLogs(instanceId), [instanceId]);
  return (
    <Section title={`Output of lab ${instanceId}`} load={load}>
      {(logs) =>
        Object.entries(logs).map(([service, output]) => (
          <div key={service}>
            <h3>{service}</h3>
            <pre>{output || "No output."}</pre>
          </div>
        ))
      }
    </Section>
  );
}

function Challenges() {
  return (
    <Section title="Challenges" load={fetchAdminCatalog}>
      {({ challenges, problems }, act) => (
        <>
          {problems.length > 0 && (
            <>
              <h3>Problems</h3>
              <ul>
                {problems.map((problem) => (
                  <li key={problem.path}>
                    <strong>{problem.path}</strong>
                    <pre>{problem.message}</pre>
                  </li>
                ))}
              </ul>
            </>
          )}
          <table>
            <thead>
              <tr>
                <th scope="col">Challenge</th>
                <th scope="col">Version</th>
                <th scope="col">Players see it</th>
                <th scope="col">Actions</th>
              </tr>
            </thead>
            <tbody>
              {challenges.map((challenge) => (
                <tr key={challenge.id}>
                  <th scope="row">
                    {challenge.available ? (
                      <Link to={`/challenges/${challenge.id}`}>{challenge.name}</Link>
                    ) : (
                      challenge.name
                    )}
                  </th>
                  <td>{challenge.content_version}</td>
                  <td>
                    {challenge.published ? "Yes" : "No"}
                    {!challenge.available && ", its files are invalid or missing"}
                    {challenge.available &&
                      challenge.published !== challenge.published_in_manifest &&
                      ", changed here"}
                  </td>
                  <td>
                    {challenge.available && (
                      <button
                        type="button"
                        aria-label={`${challenge.published ? "Hide" : "Publish"} ${challenge.name}`}
                        onClick={() =>
                          void act(() => setPublished(challenge.id, !challenge.published))
                        }
                      >
                        {challenge.published ? "Hide" : "Publish"}
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </Section>
  );
}

function Users({ currentUser }: { currentUser: string }) {
  return (
    <Section title="Accounts" load={fetchUsers}>
      {(users, act) => (
        <>
          <table>
            <thead>
              <tr>
                <th scope="col">Name</th>
                <th scope="col">Role</th>
                <th scope="col">Created</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user) => (
                <tr key={user.username}>
                  <th scope="row">{user.username}</th>
                  <td>
                    <select
                      aria-label={`Role of ${user.username}`}
                      value={user.role}
                      disabled={user.username === currentUser}
                      onChange={(event) =>
                        void act(() => setRole(user.username, event.target.value as User["role"]))
                      }
                    >
                      <option value="player">Player</option>
                      <option value="admin">Administrator</option>
                    </select>
                  </td>
                  <td>{formatTime(user.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <AccountForm
            title="Add an account"
            button="Add account"
            onSubmit={(username, password) => act(() => createUser(username, password))}
          />
          <AccountForm
            title="Set a new password"
            button="Set password"
            usernames={users.map((user) => user.username)}
            onSubmit={(username, password) => act(() => setPassword(username, password))}
          />
        </>
      )}
    </Section>
  );
}

interface AccountFormProps {
  title: string;
  button: string;
  /** Offers a choice of existing accounts instead of a text field. */
  usernames?: string[];
  onSubmit: (username: string, password: string) => Promise<boolean>;
}

function AccountForm({ title, button, usernames, onSubmit }: AccountFormProps) {
  const nameId = useId();

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    if (await onSubmit(String(data.get("username")), String(data.get("password")))) form.reset();
  }

  return (
    <form aria-label={title} onSubmit={(event) => void handleSubmit(event)}>
      <h3>{title}</h3>
      <div className="filters">
        <div>
          <label htmlFor={nameId}>Name</label>
          {usernames ? (
            <select id={nameId} name="username">
              {usernames.map((username) => (
                <option key={username}>{username}</option>
              ))}
            </select>
          ) : (
            <input id={nameId} name="username" autoComplete="off" maxLength={32} required />
          )}
        </div>
        <label>
          Password, at least 12 characters
          <input
            name="password"
            type="password"
            autoComplete="new-password"
            minLength={12}
            maxLength={256}
            required
          />
        </label>
      </div>
      <button type="submit">{button}</button>
    </form>
  );
}

function AuditLog() {
  return (
    <Section title="Recent actions" load={fetchAuditEvents}>
      {(events) =>
        events.length === 0 ? (
          <p>Nothing has happened yet.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th scope="col">Time</th>
                <th scope="col">By</th>
                <th scope="col">Action</th>
                <th scope="col">About</th>
                <th scope="col">Result</th>
              </tr>
            </thead>
            <tbody>
              {events.map((event) => (
                <tr key={event.id}>
                  <td>{formatTime(event.created_at)}</td>
                  <td>{event.username ?? "Hackin"}</td>
                  <td>{event.action}</td>
                  <td>{event.subject}</td>
                  <td>{event.outcome}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )
      }
    </Section>
  );
}
