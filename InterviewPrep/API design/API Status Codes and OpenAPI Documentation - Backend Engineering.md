
	Body of a response 
		-> return an array (bad practice )
		 -> return an object 
		 -> return data as nested object 
		 {"notifications":["marketing","replies"]} -> good practice




	
	Status Codes 
		200(OK i.e success)
		,201(CREATED ) 
		,204(NO CONTENT success but ntg comes from server ) 
		,301(moved or redirected permanently),302(redirects temp)
		,400(bad request issue in request)
		  ,401 (unauthorized )
		,403(,404(NOT FOUND the path you give is not exist )
		,500
	(internal server error or db error)



	GET many - /users 200, [] empty if ntg
	/users/123 GET single - 200,{} , 404 if not found 
	POST  -> 200, 201 ,400, 500  id , new object 
	PUT / PATCH -> 200 , 204 , 404,400,500 
	DELETE 204 

Client flow 



Authentication -> (user verification -> user is valid or not username and password )
Authorization -> { did user has access or not to the resource that he is trying }