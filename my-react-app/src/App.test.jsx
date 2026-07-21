import { render, screen, waitFor } from '@testing-library/react';
import { vi, beforeEach, test, expect } from 'vitest';
import App from './App';

beforeEach(() => {
  global.fetch = vi.fn(() =>
    Promise.resolve({
      ok: true,
      json: () =>
        Promise.resolve([
          {
            id: 1,
            name: 'Server Item',
            description: 'Loaded from API',
            price: 10.5,
            on_sale: true,
          },
        ]),
    })
  );
});

test('loads items from the python API and displays them', async () => {
  render(<App />);

  expect(screen.getByText(/Loading your items.../i)).toBeInTheDocument();

  await waitFor(() => {
    expect(screen.getByText('Server Item')).toBeInTheDocument();
  });

  expect(screen.getByText(/Loaded from API/i)).toBeInTheDocument();
});
