interface Props {
  value: string;
  onChange: (v: string) => void;
  sources?: string[];
}

const DEFAULT_SOURCES = ['all', 'google', 'duckduckgo', 'reddit', 'twitter', 'commoncrawl', 'wayback'];

export default function SourceFilter({ value, onChange, sources = DEFAULT_SOURCES }: Props) {
  return (
    <select
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:ring-2 focus:ring-visa-blue focus:border-visa-blue"
    >
      {sources.map((s) => (
        <option key={s} value={s === 'all' ? '' : s}>
          {s === 'all' ? 'All Sources' : s.charAt(0).toUpperCase() + s.slice(1)}
        </option>
      ))}
    </select>
  );
}
