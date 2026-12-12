#pragma once

// Standard includes
#include <iostream>

namespace print {

    template<typename... Args>
    void errorln(Args... args);

    template<typename... Args>
    void println(Args... args);

} // namespace print

// Template implementation
#include "print.tpp"