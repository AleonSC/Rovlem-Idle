// Saves go to Application.persistentDataPath, which the browser keeps in IndexedDB. Flush right away so a save
// made just before the tab is closed or the phone kills the page isn't lost.
mergeInto(LibraryManager.library, {
  RovlemSyncFs: function () {
    FS.syncfs(false, function (err) { if (err) console.warn("[Save] IndexedDB sync failed: " + err); });
  }
});
