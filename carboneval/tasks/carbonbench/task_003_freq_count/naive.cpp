#include <iostream>
#include <unordered_map>
#include <random>
int main() {
    const int N = 10000000;
    const int RANGE = 1000;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_int_distribution<int> dist(0, RANGE - 1);
    int* data = new int[N];
    for (int i = 0; i < N; i++) data[i] = dist(gen);
    // Naive: use std::unordered_map (O(1) average but high constant factor)
    std::unordered_map<int, int> freq;
    for (int i = 0; i < N; i++) freq[data[i]]++;
    // Output: sum of all frequencies and number of unique values
    long long total = 0;
    for (auto& [k, v] : freq) total += (long long)k * v;
    std::cout << total << " " << freq.size() << std::endl;
    delete[] data;
    return 0;
}
