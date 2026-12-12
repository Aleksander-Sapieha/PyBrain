// Standard includes
#include <string>
#include <iostream>
#include <limits>

// Custom includes
#include "print.hpp"

namespace input {
    template<typename T>
    T getInput(const std::string& prompt) {
        T value;
        std::cout << prompt;
        while(!(std::cin >> value)) {
            std::cin.clear();
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
            print::errorln("Invalid input. Please try again: ");
        }
        return value;
    }
}