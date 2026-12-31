# One answer from many photos

Read this when the user's answer is about a group and not about one thing. Examples: stock on a shelf, the share of sick plants in a garden, a box of parts with a broken one in it.

The model does not look at the group. It names each item. The user's app then counts the names.

## 1. Split the question

Write down the answer the user wants. Then pick the labels, so that counting them gives that answer.

| The user asks | Labels | Way to count |
|---|---|---|
| How many of each product are on the shelf? | the product names | count |
| How healthy is my garden? | healthy, sick | share |
| Is this box of parts fine? | good, broken | any |

Show the user this split before you plan the photos.

## 2. Test the labels

Would two people give this photo the same label? If not, the label is an opinion, for example "stylish". Tell the user that the model then learns their own opinion. If they want a general opinion, a cloud vision API is the better tool. Say so.

## 3. Get the items out of the photos

- **One item in each photo:** name the whole photo. In the kit this is `classify` with no box.
- **Many items in one photo, with a classifier kit:** `findAndName`. Its finder knows only everyday objects, so it can miss special things. Test this early, on a few photos.
- **Many items in one photo, and the finder misses them:** train a detector (`--kind detect`, see `check-and-train.md`).

Take each item once. The same item in two photos counts two times.

## 4. Count the names

Write one small function in the user's app. It takes the list of names, with an empty name for an unknown item. It is not model code, so you can write it.

An item is unknown when its best label is "other" or the score is under 0.6. `findAndName` does this for you: its name is empty. `classify` does not, so use the same rule on its first answer. A detector gives no unknown items: things it misses are not in the list. Tell the user that.

- **count:** the number of items for each label, and the number of unknown items.
- **share:** the items with the label, divided by the known items. Show the numbers too: "7 of 10 healthy, 2 not sure".
- **any:** one item with the bad label decides the answer. If there is no bad item but some are unknown, the answer is "check these by hand". Never say "fine" then. With no items at all, say "nothing found".

More rules:

- Always show how many items are unknown.
- With under 10 known items, show the counts and no percent.
- If no item is known, or more than one third of all items are unknown, give no share. Ask for new photos of the unknown items.
- Do not call the answer exact. Each wrong name changes it.

## 5. Test the answer

The test score of the model is about single items. It does not test the group answer. Before the user ships, they count at least three groups by hand and compare them with the app.
