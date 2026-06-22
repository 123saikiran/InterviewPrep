1. **It is the root of package java.util.***

2. **Represents a group of objects as a Single Unit.**
3. **Dynamic in Size ( Can grow or Shrink)**
4. **Provide Simple Actions ( add(),remove(),clear())**
5. **Stores Elements of a Specific type using Generics.**

**Declaration** 

`Public interface Collection<E> extends Iterable<E>{`

`}`

Object Creation of Collection Interface / Collection types

`Collection<String> list = new ArrayList<>();`


Java gives you a helper class called `Collections` (plural) that works on any collection:
```

Collections.sort(list);         // sort it
Collections.shuffle(list);      // randomize
Collections.reverse(list);      // flip order
Collections.max(list);          // find biggest
Collections.frequency(list, x); // count occurrences
```

[[Sub Interfaces]]

#### Fail-fast iterators

If you modify a collection _while looping over it_, Java throws a `ConcurrentModificationException`. It's a safety mechanism — use `Iterator.remove()` instead if you need to delete while iterating.

#### Thread safety

Most collections are **not thread-safe** by default. If multiple threads touch the same list, you'll get corruption. Solutions:

- `Collections.synchronizedList(list)` — wraps any list in a thread-safe shell
- `CopyOnWriteArrayList` — safer for read-heavy concurrent use
- `ConcurrentHashMap` — the go-to thread-safe map
#### Comparable vs Comparator

When sorting custom objects, you have two options:

- **Comparable** — the object knows how to compare itself (`implements Comparable<T>`)
- **Comparator** — an external rule you pass in (`Comparator.comparing(Person::getName)`)
### Choosing the right container — a cheat sheet

| Need                          | Use                 |
| ----------------------------- | ------------------- |
| Ordered list, fast reads      | `ArrayList`         |
| Frequent insertions/deletions | `LinkedList`        |
| No duplicates, fast lookup    | `HashSet`           |
| No duplicates, sorted         | `TreeSet`           |
| Key-value pairs, fast lookup  | `HashMap`           |
| Key-value pairs, sorted keys  | `TreeMap`           |
| Priority-based processing     | `PriorityQueue`     |
| Thread-safe map               | `ConcurrentHashMap` |
