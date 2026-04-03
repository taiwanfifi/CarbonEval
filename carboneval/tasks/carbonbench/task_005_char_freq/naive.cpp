#include <iostream>
#include <map>
#include <random>
int main() {
    const int N = 50000000;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_int_distribution<int> dist(0, 255);
    char* data = new char[N];
    for (int i = 0; i < N; i++) data[i] = (char)dist(gen);
    // Naive: use std::map (ordered, O(log n) per lookup)
    std::map<char, int> freq;
    for (int i = 0; i < N; i++) freq[data[i]]++;
    // Output: weighted sum and unique count
    long long total = 0;
    for (auto& [k, v] : freq) total += (long long)(unsigned char)k * v;
    std::cout << total << " " << freq.size() << std::endl;
    delete[] data;
    return 0;
}
