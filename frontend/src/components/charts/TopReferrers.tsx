import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { VISA_COLORS } from '../../utils/colors';

interface Props {
  data: { domain: string; count: number }[];
}

export default function TopReferrers({ data }: Props) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
      <h3 className="text-lg font-semibold text-visa-navy mb-4">Top Referrers</h3>
      {data.length === 0 ? (
        <p className="text-gray-400 text-center py-8">No data yet</p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data.slice(0, 10)} layout="vertical">
            <CartesianGrid strokeDasharray="3 3" stroke={VISA_COLORS.lightGray} />
            <XAxis type="number" tick={{ fontSize: 12 }} />
            <YAxis
              type="category"
              dataKey="domain"
              width={150}
              tick={{ fontSize: 11 }}
              tickFormatter={(v) => v.length > 25 ? v.slice(0, 22) + '...' : v}
            />
            <Tooltip />
            <Bar dataKey="count" fill={VISA_COLORS.blue} radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
