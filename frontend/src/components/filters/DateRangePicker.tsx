interface Props {
  dateFrom: string;
  dateTo: string;
  onFromChange: (v: string) => void;
  onToChange: (v: string) => void;
}

export default function DateRangePicker({ dateFrom, dateTo, onFromChange, onToChange }: Props) {
  return (
    <div className="flex items-center space-x-2">
      <input
        type="date"
        value={dateFrom}
        onChange={(e) => onFromChange(e.target.value)}
        className="border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:ring-2 focus:ring-visa-blue"
      />
      <span className="text-gray-400">to</span>
      <input
        type="date"
        value={dateTo}
        onChange={(e) => onToChange(e.target.value)}
        className="border border-gray-300 rounded-lg px-3 py-2 text-sm bg-white focus:ring-2 focus:ring-visa-blue"
      />
    </div>
  );
}
