here think like java is like a universal language
JDK is a development kit to run java applications _> think like 
JDK is a restaurant , JRE only needed to run the program it's like an 
environment to run it . think it as a kitchen 
and JVM is who actually runs the program it is an interpreter  


## Identifiers in java 
static , public ,  main , names of variables , 

#### Data types in Java

java data types are defined as statically typed - i.e means these are pre defined with size as a part of programming language . 

in java 2 types of data types -> 
primitive , and non primitive 

### **Records** (Java 16+)

**What is it?**

- A special class type designed for **immutable data carriers** (DTOs, Value Objects, Request/Response).
- - All fields are final by default → **Immutability by default**
- Minimal API surface (very clean)
```
- public record UserResponse(
    Long id,
    String name,
    String email,
    LocalDateTime createdAt
) {
    // Compact constructor for validation
    public UserResponse {
        if (email == null || email.isBlank()) {
            throw new IllegalArgumentException("Email is required");
        }
    }
}
```
**Best Use in Spring Boot:**

- DTOs, API Request/Response, Value Objects, JPA Projections

**Rule of Thumb**: If your class has only data and no behavior → Use **Record**
# Why Companies Prefer Records Now

## 1. Less Boilerplate

Huge reduction in code.

---

## 2. Immutable by Default

Very useful in:

- APIs
- Multithreading
- Microservices

---DTOs are still widely used. 
Modern Java applications often implement DTOs using Records because they reduce boilerplate code and provide immutability by default.

# BUT Records Are NOT Always Better

Important interview point.

Use normal classes when:

- mutable objects needed
- setters required
- JPA entities involved
- inheritance needed
- complex business logic exists

---

# VERY IMPORTANT

## Records should NOT usually be used as JPA Entities

Oops : 
Why oops -> object oriented programming it's a 