import type { ReactNode } from 'react';

interface Props {
  title: string;
  children: ReactNode;
}

export default function PageLayout({ title, children }: Props) {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <h1 className="text-2xl font-bold text-visa-navy mb-6">{title}</h1>
      {children}
    </div>
  );
}
