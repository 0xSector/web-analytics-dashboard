import {
  useReactTable,
  getCoreRowModel,
  flexRender,
  createColumnHelper,
  type SortingState,
} from '@tanstack/react-table';
import { useState } from 'react';
import type { Mention } from '../../api/types';
import { formatDate, truncate, sentimentColor } from '../../utils/formatters';

const col = createColumnHelper<Mention>();

const columns = [
  col.accessor('source_type', {
    header: 'Source',
    cell: (info) => (
      <span className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-visa-navy/10 text-visa-navy">
        {info.getValue()}
      </span>
    ),
  }),
  col.accessor('page_title', {
    header: 'Title',
    cell: (info) => (
      <a
        href={info.row.original.url}
        target="_blank"
        rel="noopener noreferrer"
        className="text-visa-blue hover:underline"
      >
        {truncate(info.getValue() || info.row.original.url, 60)}
      </a>
    ),
  }),
  col.accessor('snippet', {
    header: 'Snippet',
    cell: (info) => <span className="text-gray-600 text-sm">{truncate(info.getValue(), 80)}</span>,
  }),
  col.accessor('author', {
    header: 'Author',
    cell: (info) => <span className="text-sm">{info.getValue() || '—'}</span>,
  }),
  col.accessor('sentiment', {
    header: 'Sentiment',
    cell: (info) => {
      const s = info.getValue();
      if (!s) return <span className="text-gray-400">—</span>;
      return (
        <span className={`text-sm font-medium ${sentimentColor(s.label)}`}>
          {s.label} ({s.score.toFixed(2)})
        </span>
      );
    },
  }),
  col.accessor('discovered_at', {
    header: 'Discovered',
    cell: (info) => <span className="text-sm text-gray-500">{formatDate(info.getValue())}</span>,
  }),
];

interface Props {
  data: Mention[];
  total: number;
  page: number;
  pageSize: number;
  onPageChange: (page: number) => void;
  onSortChange: (sort: string, dir: string) => void;
}

export default function MentionsTable({ data, total, page, pageSize, onPageChange, onSortChange }: Props) {
  const [sorting, setSorting] = useState<SortingState>([]);

  const table = useReactTable({
    data,
    columns,
    state: { sorting },
    onSortingChange: (updater) => {
      const next = typeof updater === 'function' ? updater(sorting) : updater;
      setSorting(next);
      if (next.length > 0) {
        onSortChange(next[0].id, next[0].desc ? 'desc' : 'asc');
      }
    },
    getCoreRowModel: getCoreRowModel(),
    manualSorting: true,
  });

  const totalPages = Math.ceil(total / pageSize);

  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            {table.getHeaderGroups().map((hg) => (
              <tr key={hg.id}>
                {hg.headers.map((header) => (
                  <th
                    key={header.id}
                    className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider cursor-pointer hover:bg-gray-100"
                    onClick={header.column.getToggleSortingHandler()}
                  >
                    {flexRender(header.column.columnDef.header, header.getContext())}
                    {{ asc: ' ↑', desc: ' ↓' }[header.column.getIsSorted() as string] ?? ''}
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {data.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="px-4 py-12 text-center text-gray-400">
                  No mentions found
                </td>
              </tr>
            ) : (
              table.getRowModel().rows.map((row) => (
                <tr key={row.id} className="hover:bg-gray-50">
                  {row.getVisibleCells().map((cell) => (
                    <td key={cell.id} className="px-4 py-3 whitespace-nowrap">
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
      {totalPages > 1 && (
        <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200">
          <p className="text-sm text-gray-500">
            Showing {(page - 1) * pageSize + 1}–{Math.min(page * pageSize, total)} of {total}
          </p>
          <div className="flex space-x-1">
            <button
              onClick={() => onPageChange(page - 1)}
              disabled={page <= 1}
              className="px-3 py-1 text-sm rounded border border-gray-300 disabled:opacity-50 hover:bg-gray-50"
            >
              Prev
            </button>
            <button
              onClick={() => onPageChange(page + 1)}
              disabled={page >= totalPages}
              className="px-3 py-1 text-sm rounded border border-gray-300 disabled:opacity-50 hover:bg-gray-50"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
