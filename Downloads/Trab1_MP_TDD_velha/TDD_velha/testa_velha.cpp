
/**
 * \file testa_velha.cpp
 */

#include "velha.hpp"

#define CATCH_CONFIG_MAIN
#define CATCH_CONFIG_NO_POSIX_SIGNALS
#include "catch.hpp"
  


TEST_CASE( "Testa velha", "[single-file]" ) {

	int teste_ganhar_linha[3][3]= {     {2,2,2 },
										{1,1,0 },
										{0,0,1 } 
	
	};
	


	
												
    REQUIRE(VerificaVelha(teste_ganhar_linha) == 2 );



}
