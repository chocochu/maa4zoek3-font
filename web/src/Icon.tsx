const paths = {
  download: "M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4",
  tiles: "M4 5h6v14H4zM12 5l6-1 3 14-6 1z",
  score: "M8 15l-1 7 5-3 5 3-1-7M19 9a7 7 0 1 1-14 0 7 7 0 0 1 14 0Z",
  swap: "M3 8h17l-4-4M21 16H4l4 4",
  game: "M9 5h6q5-1 6 6l1 6q-1 5-6-1H8q-5 6-6 1l1-6q1-7 6-6M6 10.5h5M8.5 8v5M15 11h.2M18 9h.2",
  sort: "M4 5h8M4 10h6M4 15h4M17 4v16m-4-4 4 4 4-4",
  shuffle: "M3 6h2c6 0 7 12 13 12h3m-4-4 4 4-4 4M3 18h2q3 0 5-4m4-5q2-3 4-3h3m-4-4 4 4-4 4",
  reset: "M4 10a8 8 0 1 1 1 7M4 4v6h6",
  close: "M6 6l12 12M6 18 18 6",
  input: "M4 6l6 6-6 6m8 0h8",
  keyboard: "M2 5h20v14H2zM6 9h.5m3 0h.5m3 0h.5m3 0h.5M6 12h.5m3 0h.5m3 0h.5m3 0h.5M8 15h8",
};

export function Icon({ name }: { name: keyof typeof paths | "language" | "watch" }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      {name === "language" ? (
        <>
          <circle cx="12" cy="12" r="10" />
          <ellipse cx="12" cy="12" rx="4.5" ry="10" />
          <path d="M2 12h20" />
        </>
      ) : name === "watch" ? (
        <>
          <circle cx="12" cy="12" r="11" fill="currentColor" stroke="none" />
          <path d="M10 7.5v9l7-4.5z" fill="var(--paper)" stroke="none" />
        </>
      ) : (
        <path d={paths[name]} />
      )}
    </svg>
  );
}
