/*
 * sample_cpp_clean.cpp — sample_cpp_smells.cpp refactored per
 * rules/universal.md + languages/cpp.md. Same surface area, zero
 * detector hits.
 */

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>


class Shape {
public:
    Shape() = default;
    // Deleted functions are not manual deletes
    Shape(const Shape &) = delete;
    Shape &operator=(const Shape &) = delete;
    // Virtual destructor makes deletion through a base pointer safe
    virtual ~Shape() = default;
    virtual double area() const { return 0.0; }
};


class Connection {
public:
    // The destructor never throws; close() reports failures instead
    ~Connection() { open_ = false; }

    void close() {
        if (!open_) {
            throw std::runtime_error("already closed");
        }
        open_ = false;
    }

private:
    bool open_ = true;
};


void clear_ownership() {
    // make_unique replaces the new / delete pair
    auto shape = std::make_unique<Shape>();
    std::cout << shape->area() << '\n';
}


std::uint32_t read_header(const char *bytes) {
    // memcpy is the well-defined way to read an integer out of raw bytes
    std::uint32_t header = 0;
    std::memcpy(&header, bytes, sizeof(header));
    return header;
}


void report_everything() {
    try {
        clear_ownership();
    } catch (const std::runtime_error &e) {
        std::cerr << "render failed: " << e.what() << '\n';
    } catch (...) {
        std::cerr << "unknown failure\n";
        throw;
    }
}


void safe_strings(const std::string &input) {
    // std::string manages its own bounds
    const std::string dest = input + "!";
    // Format string is a literal; input is an argument
    std::printf("%s\n", dest.c_str());
}


void joined_worker() {
    std::thread worker(report_everything);
    worker.join();
}


void print_all(const std::vector<int> &values) {
    for (int value : values) {
        std::cout << value << '\n';
    }
    // A single flush after the loop is fine
    std::cout << std::endl;
}
