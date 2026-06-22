API -> Application programming interface 

RESTFul -> that follows REST principle -> Representational state transfer 

REST -> uses HTTP , (JSON)

-> SOAP -> Alternative to REST 
                       (legacy systems , enterprise XML)
   -> GraphQL -> frontend provides query 
```
APP 1{backend} (has multiple endpoints ) <- RESTAPI -> APP 2 {frontend} 
```

```
APP 1 {backend} (only one endpoint graphql connects to frontend) <- GraphQL -> App 2 {frontend}
```

WebSocket-> bidirectional connection 

	Backend  (<->open<->)    Frontend

	 these websockets are useful for realtime data ex chat application 
	


RestFul APIs

Json -> javascript object notation 
{
"name":"value",
"age":93
}

	Endpoints -> combination of method + path (URL){resource location}

	mysite.com/api/v2/resource/id (id is substituted in an integer )

	GET -> 
		/posts/{id}/comments  -> /posts/123/comments  all post comments 

POST -> 


	/posts/{id}/comments
	same url but method is diff because we are adding data , in headers body of comments 

	GET by ID
	/comments/{id} get specific comment

	PUT /comments/{id} -> replace / update specific comment

	PATCH /comments/{id} -> partially update 
	DELETE /comments/{id} -> delete 
	POST /comments/{id}/reply -> reply to comment 
		
	Nested Data vs Filtering 
	nested data /posts/{id}/comments -> simple data {post users }
		Filtering /comments?post_id={id} -> query parameter 
	complex access patterns? -> use Query parameter 


	Query parameters  vs body vs path 

		query params , body {in URL } sensitive ? NOO !! 
	Ids usually passed in path  -> /123 -> unique page or value ref (for identifying )

		filtering or sorting  for query params  {same data }
	/cars?color=blue & brand=bmw & sort=price_asc


	Body {any sensitive data goes to body} 
		/register?username=sai&password=*** -> BADDD
			body 
			/register 
			{
			}
		