// src/components/BookmarkList.tsx (update the display part)
<div key={bookmark.id} className="border p-4 rounded-lg">
  <h3 className="font-semibold truncate">
    {bookmark.title || bookmark.url}
  </h3>
  <p className="text-sm text-gray-600 truncate">{bookmark.url}</p>
  {bookmark.summary && (
    <div className="mt-2">
      <p className="text-sm font-medium text-gray-700">Summary:</p>
      <p className="text-sm text-gray-700 mt-1">{bookmark.summary}</p>
    </div>
  )}
  {bookmark.entities && (
    <div className="mt-2">
      <p className="text-sm font-medium text-gray-700">Tags:</p>
      <div className="flex flex-wrap gap-1 mt-1">
        {JSON.parse(bookmark.entities).map((entity: string, index: number) => (
          <span key={index} className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
            {entity}
          </span>
        ))}
      </div>
    </div>
  )}
  <p className="text-xs text-gray-400 mt-2">
    Added {new Date(bookmark.createdAt).toLocaleDateString()}
  </p>
</div>