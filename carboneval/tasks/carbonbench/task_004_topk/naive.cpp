#include <iostream>
#include <vector>
#include <algorithm>
#include <random>
int main() {
    const int N = 10000000;
    const int K = 100;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_int_distribution<int> dist(0, 1000000000);
    std::vector<int> data(N);
    for (int i = 0; i < N; i++) data[i] = dist(gen);
    // Naive: fully sort then take top K
    std::sort(data.begin(), data.end(), std::greater<int>());
    long long checksum = 0;
    for (int i = 0; i < K; i++) checksum += data[i];
    std::cout << checksum << std::endl;
    return 0;
}
