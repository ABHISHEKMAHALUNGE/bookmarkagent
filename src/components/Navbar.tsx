// src/components/Navbar.tsx
'use client';

import { useSession, signIn, signOut } from "next-auth/react";

export default function Navbar() {
  const { data: session } = useSession();

  return (
    <nav className="flex justify-between items-center p-4 bg-blue-600 text-white">
      <div className="text-xl font-bold">BookmarkAgent</div>
      <div>
        {session ? (
          <div className="flex items-center gap-4">
            <p>Welcome, {session.user?.name}</p>
            <img
              src={session.user?.image || ''}
              alt="User Avatar"
              className="w-8 h-8 rounded-full"
            />
            <button
              onClick={() => signOut()}
              className="bg-white text-blue-600 px-4 py-2 rounded"
            >
              Sign Out
            </button>
          </div>
        ) : (
          <button
            onClick={() => signIn('github')}
            className="bg-white text-blue-600 px-4 py-2 rounded"
          >
            Sign In with GitHub
          </button>
        )}
      </div>
    </nav>
  );
}