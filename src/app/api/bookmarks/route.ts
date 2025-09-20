// src/app/api/bookmarks/route.ts
import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/prisma';

export async function POST(request: NextRequest) {
  try {
    // For now, we'll hardcode a user ID since auth is not working
    // TODO: Replace this with actual user ID from session once auth is fixed
    const TEST_USER_ID = 'cmfs1sx2y0000zw4uclmtkon8'; // You'll need to get a real user ID from your database

    const { url } = await request.json();

    if (!url) {
      return NextResponse.json(
        { error: 'URL is required' },
        { status: 400 }
      );
    }

    // Basic URL validation
    try {
      new URL(url);
    } catch {
      return NextResponse.json(
        { error: 'Invalid URL' },
        { status: 400 }
      );
    }

    // Create the bookmark in the database with a "pending" status
   // src/app/api/bookmarks/route.ts
const bookmark = await prisma.bookmark.create({
  data: {
    url,
    userId: TEST_USER_ID,
    title: url,
    status: 'pending', // Add this
  },
});
    // TODO: Here we would send a message to a queue for the Python worker to process
    // For now, we'll just log it
    console.log('Bookmark created, ready for processing:', bookmark.id);

    return NextResponse.json(
      { message: 'Bookmark added successfully', bookmarkId: bookmark.id },
      { status: 201 }
    );

  } catch (error) {
    console.error('Error creating bookmark:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}