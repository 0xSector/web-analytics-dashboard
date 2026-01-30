import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

interface Props {
  positive: number;
  neutral: number;
  negative: number;
  averageScore: number;
}

export default function SentimentGauge({ positive, neutral, negative, averageScore }: Props) {
  const data = [
    { name: 'Positive', value: positive, color: '#10B981' },
    { name: 'Neutral', value: neutral, color: '#6B7280' },
    { name: 'Negative', value: negative, color: '#EF4444' },
  ];

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-visa-navy">Sentiment</h3>
        <span className={`text-sm font-medium px-2 py-1 rounded ${
          averageScore > 0.05 ? 'bg-green-100 text-green-700' :
          averageScore < -0.05 ? 'bg-red-100 text-red-700' :
          'bg-gray-100 text-gray-700'
        }`}>
          Avg: {averageScore.toFixed(2)}
        </span>
      </div>
      {positive + neutral + negative === 0 ? (
        <p className="text-gray-400 text-center py-8">No data yet</p>
      ) : (
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="name" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} />
            <Tooltip />
            <Bar dataKey="value" radius={[4, 4, 0, 0]}>
              {data.map((entry, index) => (
                <Cell key={index} fill={entry.color} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
