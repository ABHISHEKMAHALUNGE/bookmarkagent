// src/components/DashboardClient.tsx
'use client';

import { useSession, signIn } from "next-auth/react";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import AddBookmarkForm from "@/components/AddBookmarkForm"; // Import the new form

export default function DashboardClient() {
  const { data: session, status } = useSession();
  const router = useRouter();

  // Redirect to homepage if not authenticated
  useEffect(() => {
    if (status === "unauthenticated") {
      router.push("/");
    }
  }, [status, router]);

  if (status === "loading") {
    return (
      <div className="flex justify-center items-center h-64">
        <p>Loading your dashboard...</p>
      </div>
    );
  }

  if (!session) {
    return null; // Will redirect due to the useEffect above
  }

  return (
    <div>
      <h1 className="text-3xl font-bold mb-8">Your Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {/* Card for adding a new bookmark */}
        <div className="bg-white p-6 rounded-lg shadow-md border">
          <h2 className="text-xl font-semibold mb-4">Add a New Bookmark</h2>
          <p className="text-gray-600 mb-4">Paste a URL to let the AI agent process it.</p>
          {/* Replace the placeholder with the actual form */}
          <AddBookmarkForm />
        </div>

        {/* Card for viewing bookmarks */}
        <div className="bg-white p-6 rounded-lg shadow-md border">
          <h2 className="text-xl font-semibold mb-4">Your Bookmarks</h2>
          <p className="text-gray-600">Your saved links will appear here once processed.</p>
          {/* We will list bookmarks here later */}
        </div>
      </div>
    </div>
  );
}