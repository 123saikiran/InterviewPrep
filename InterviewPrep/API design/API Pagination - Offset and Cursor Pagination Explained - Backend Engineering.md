	pagination
		lets say there are 10,000 elements 
		Database -> API -> {lot of data} ->  client

			make it to ideal page size -> how many you would want to return 
		
		
		API Structure for pagination 
		       {
				       "data" : [...],
				       "count":721,
				       "next":nextPage Url
				       "prev":prev url
				    
				       
		       }

	Types of pagination
	
	   Offset based pagination _> {page attribute , offset+limit_
	   
	   GET /comments?page=3
	   page_size = 20 { in the backend }
	   page 1  = 1-20
	   page 2 = 21-40
	   page 3 = 41-60 {this will return in the result }
	   
	   
		   Query  SQL page = 3 Select * from comments  Order BY id 
		   Limit 20  OFFSET 40 // this will start with 41st row 
		here limit and offset values comes from frontend 
			offset=(page-1)*page-size;
			
	   Cursor based Pagination 

			pointer to last record seen
		1 2 3 | 4 5 6 | 7 8 9 | 10
		
			
			
			