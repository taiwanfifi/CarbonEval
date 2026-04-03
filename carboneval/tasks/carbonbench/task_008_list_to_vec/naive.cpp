#include <iostream>
#include <list>
#include <random>
int main() {
    const int N = 5000000;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_int_distribution<int> dist(0, 1000000);
    std::list<int> data;
    for (int i = 0; i < N; i++) data.push_back(dist(gen));
    // Sum all elements (linked list = cache-unfriendly traversal)
    long long sum = 0;
    for (auto& v : data) sum += v;
    std::cout << sum << std::endl;
    return 0;
}
