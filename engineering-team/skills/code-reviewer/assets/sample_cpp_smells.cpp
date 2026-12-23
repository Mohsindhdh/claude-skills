/*
 * sample_cpp_smells.cpp — labelled instances of every C++-specific pattern
 * the code-reviewer skill flags. Every smell is annotated inline with the
 * rule from languages/cpp.md.
 *
 * Refactored counterpart: sample_cpp_clean.cpp
 */

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>


// RULE: virtual methods but no virtual destructor
class Shape {
public:
    virtual double area() const { return 0.0; }
};


class Connection {
public:
    // RULE: exception thrown from a destructor
    ~Connection() noexcept(false) {
        if (open_) {
            throw std::runtime_error("still open");
        }
    }

private:
    bool open_ = false;
};


void leaky_ownership() {
    // RULE: raw new — owning pointer without a smart pointer
    Shape *shape = new Shape();
    std::cout << shape->area() << '\n';
    // RULE: manual delete outside a destructor
    delete shape;
}


std::uint32_t read_header(const char *bytes) {
    // RULE: reinterpret_cast without justification
    return *reinterpret_cast<const std::uint32_t *>(bytes);
}


void swallow_everything() {
    try {
        leaky_ownership();
    } catch (const std::runtime_error &e) {
        // RULE: empty handler hides the failure
    } catch (...) {
        // RULE: catch-all without logging or rethrowing
        int ignored = 0;
        (void)ignored;
    }
}


void unsafe_strings(const char *input) {
    char dest[16];
    // RULE: banned function strcpy() — no bounds check
    strcpy(dest, input);
    // RULE: banned function strcat() — no bounds check
    strcat(dest, "!");
    // RULE: banned function sprintf() — no bounds check
    sprintf(dest, "%s", input);
    // RULE: format-string vulnerability — CWE-134
    printf(input);
}


void fire_and_forget() {
    std::thread worker(swallow_everything);
    // RULE: detached thread with no lifetime coordination
    worker.detach();
}


void print_all(const std::vector<int> &values) {
    for (int value : values) {
        // RULE: std::endl in a loop flushes every iteration
        std::cout << value << std::endl;
    }
}
