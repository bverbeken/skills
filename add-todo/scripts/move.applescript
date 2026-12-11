on run argv
	set listName to item 1 of argv
	tell application id "com.culturedcode.ThingsMac"
		repeat with todoId in rest of argv
			move to do id (todoId as text) to list listName
		end repeat
	end tell
end run
