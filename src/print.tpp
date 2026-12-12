// Standard includes
#include <iostream>

namespace print {

    template<typename... Args>
    void errorln(Args... args) {
        ((std::cerr << " " << args), ...);
        std::cerr << "\n";
    }
    template<typename... Args>
    void println(Args... args) {
        ((std::cout << " " << args), ...);
        std::cout << "\n";
    }

} // namespace print