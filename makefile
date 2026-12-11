linux:
	@mkdir -p build
	@g++ -std=c++26 -o build/pybrain src/pybrain.cpp -I/usr/include/python3.13 -lpython3.13
