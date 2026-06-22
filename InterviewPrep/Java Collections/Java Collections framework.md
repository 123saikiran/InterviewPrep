Java collections framework is a Set of classes and interfaces that provide ready made Data Structures ( to store and manipulate Group of Objects efficiently)

What it provides -> Collection Interfaces Like : 
```

Collection                                     Map
├── List(Vector->Stack)                      ├── HashMap
│   ├── ArrayList                            ├── LinkedHashMap
│   └── LinkedList                           └── TreeMap
├── Set
│   ├── HashSet
│   ├── LinkedHashSet
│   └── TreeSet
└── Queue
    ├── PriorityQueue
    └── LinkedList (yes, again)
```

 Why Map is include in Collection Framework ? 
 ==`Map` is **part of the Java Collections Framework**, but it is **not a subtype of the `Collection` interface**.==

### Why?

==The `Collection` interface is designed to store **individual elements**.==


###### **Features Of Java Collection FrameWork :** 
1. Provides Ready To Use DataStructures ( eg. ArrayList,HashSet,HashMap)
2. Offers Interfaces ( Collection , List , Set, Map , Queue) to Define Standard Behavior
3. Supports Dynamic Resizing, Unlike Arrays with fixed size.
4. ==Includes Algorithms (Sorting, Searching, Iteration) via the Collections Utility Class== 


[[Collection Interface]]

[[Sub Interfaces]]

#### Map  Interface— "a dictionary"

Maps pair a **key** to a **value**. Look up by key, get the value instantly.

- **HashMap** — fastest, no order guarantee.
- **LinkedHashMap** — remembers insertion order.
- **TreeMap** — keys always sorted.

`Map<String, Integer> scores = new HashMap<>();`
`scores.put("Alice", 95);`
`scores.put("Bob", 87);`
`scores.get("Alice"); // 95`

==Maps aren't technically part of the `Collection` interface, but they're very much part of the framework.==


**The key interfaces:**

- `Iterable` → you can loop over it
- `Collection` → add, remove, size, contains
- `List` → indexed access
- `Set` → no duplicates
- `Queue` → FIFO ordering
- `Map` → key-value pairs
