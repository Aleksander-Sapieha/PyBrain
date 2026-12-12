#pragma once

// Standard includes
#include <string>

namespace input {
    template<typename T>
    T getInput(const std::string& prompt);
}

// Template implementation include
#include "input.tpp"
