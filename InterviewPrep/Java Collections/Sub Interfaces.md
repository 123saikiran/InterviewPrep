# List Interface

==**Represents an Ordered Collection That allows duplicates**== 
Elements can be accessed by index.
Implemented Classes -> ArrayList, LinkedList, Vector, Stack 

`public interface List<E> extends Collection<E>  {`

`}`

A List keeps things **in the order you added them**, and allows duplicates.

- **ArrayList** — like a notebook with numbered pages. Fast to read any page directly, slow to insert in the middle (you have to shift everything).
- **LinkedList** — like a chain of paper slips, each pointing to the next. Fast to insert anywhere, slow to jump to page 500 directly.

# Set Interface 

==Represents an Unordered Collection with no duplicate elements.== 

==Implementing classes -> HashSet, TreeSet, LinkedHashSet,EnumSet,CopyOnArraySet==

`Public Interface Set<E> extends Collection<E> {`
`}`


A Set is like a guest list — each name appears **only once**.

- **HashSet** — blazing fast, but no guaranteed order. Like a jumbled bag.
- **LinkedHashSet** — same speed, but remembers insertion order.
- **TreeSet** — always **sorted** alphabetically or by natural order. Slightly slower.

# SortedSet Interface 

==**Extends Set Interface and Maintains Element in a SortedOrder**==
Provides methods to handle Range-based Operations 

## **implementing classes -> TreeSet**

`Public interface SortedSet<E> extends Set<E> {`

`}`

# NavigableSet Interface

Extends SortedSet and provides Navigation 
Methods like lower(), floor(), ceiling(),and higher()

Implementing class TreeSet


# Queue Interface

==Represents a collection following FIFO(First In First Out) order==

Implementing Classes -> PriorityQueue, ArrayDeque, LinkedList
```

Public interface Queue<E> extends Collection<E>{}
```


First in, first out. You add to the back, remove from the front.

- **PriorityQueue** — not truly first-in-first-out. Instead, the item with the **highest priority** (smallest number, or custom rule) exits first. Like an ER triage line.

# **# Deque Interface** 

Extends Queue interface and allows elements to be added/removed from both the ends

Implementing classes -> ArrayDeque, LinkedList

`public interface Deque<E> extends Queue<E>{`
`}`
