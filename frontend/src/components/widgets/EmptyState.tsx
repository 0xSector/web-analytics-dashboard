interface Props {
  message: string;
  action?: string;
  onAction?: () => void;
}

export default function EmptyState({ message, action, onAction }: Props) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-12 text-center">
      <div className="text-gray-400 text-5xl mb-4">&#x1F50D;</div>
      <p className="text-gray-500 text-lg">{message}</p>
      {action && onAction && (
        <button
          onClick={onAction}
          className="mt-4 px-4 py-2 bg-visa-navy text-white rounded-lg hover:bg-visa-navy-light transition-colors"
        >
          {action}
        </button>
      )}
    </div>
  );
}
