import { useState } from "react";
import { Link } from "react-router";
import { type ChallengeSummary, fetchCatalog } from "../api";
import { LoadError, label } from "../ui";
import { useLoad } from "../useLoad";

const DIFFICULTIES = ["beginner", "intermediate", "advanced"];

export function CatalogPage() {
  const [state, reload] = useLoad(fetchCatalog);

  return (
    <>
      <h1>Challenges</h1>
      {state.kind === "loading" && <p role="status">Loading challenges…</p>}
      {state.kind === "error" && <LoadError message={state.message} onRetry={reload} />}
      {state.kind === "loaded" &&
        (state.data.challenges.length === 0 ? (
          <p>No challenges have been published yet.</p>
        ) : (
          <>
            <p>{state.data.start_blocker ?? "Choose a challenge to start its lab."}</p>
            <Catalog
              challenges={state.data.challenges}
              completedIds={new Set(state.data.completed_ids)}
            />
          </>
        ))}
    </>
  );
}

interface CatalogProps {
  challenges: ChallengeSummary[];
  completedIds: Set<string>;
}

function Catalog({ challenges, completedIds }: CatalogProps) {
  const [category, setCategory] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [search, setSearch] = useState("");
  const words = search.toLowerCase().split(/\s+/).filter(Boolean);
  const categories = [...new Set(challenges.map((challenge) => challenge.category))].sort();
  const shown = challenges.filter(
    (challenge) =>
      (!category || challenge.category === category) &&
      (!difficulty || challenge.difficulty === difficulty) &&
      words.every((word) => searchText(challenge).includes(word)),
  );

  return (
    <>
      <div className="filters">
        <label>
          Search
          <input type="search" value={search} onChange={(event) => setSearch(event.target.value)} />
        </label>
        <Filter name="Category" options={categories} value={category} onChange={setCategory} />
        <Filter
          name="Difficulty"
          options={DIFFICULTIES}
          value={difficulty}
          onChange={setDifficulty}
        />
      </div>
      <p role="status">
        {shown.length === 0
          ? "No challenges match these filters."
          : `Showing ${shown.length} of ${challenges.length}`}
      </p>
      <ul className="cards">
        {shown.map((challenge) => (
          <li key={challenge.id}>
            <h2>
              <Link to={`/challenges/${challenge.id}`}>{challenge.name}</Link>
            </h2>
            <p>{challenge.description}</p>
            <p className="meta">
              {label(challenge.category)} · {label(challenge.difficulty)} · {challenge.points}{" "}
              points · about {challenge.estimated_minutes} min
              {completedIds.has(challenge.id) && <strong> · ✓ Completed</strong>}
              {challenge.locked_by !== null && (
                <strong> · 🔒 Complete {challenge.locked_by} first</strong>
              )}
            </p>
            {challenge.tags.length > 0 && (
              <ul className="tags" aria-label={`Tags of ${challenge.name}`}>
                {challenge.tags.map((tag) => (
                  <li key={tag}>
                    <button type="button" onClick={() => setSearch(tag)}>
                      {tag}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </li>
        ))}
      </ul>
    </>
  );
}

function searchText(challenge: ChallengeSummary): string {
  const { name, description, category, tags } = challenge;
  return [name, description, category, ...tags].join(" ").toLowerCase();
}

interface FilterProps {
  name: string;
  options: string[];
  value: string;
  onChange: (value: string) => void;
}

function Filter({ name, options, value, onChange }: FilterProps) {
  return (
    <label>
      {name}
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => (
          <option key={option} value={option}>
            {label(option)}
          </option>
        ))}
      </select>
    </label>
  );
}
