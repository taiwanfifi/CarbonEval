#include <iostream>
#include <random>
#include <algorithm>
int main() {
    const int N = 30000;
    const int TARGET = 500000;
    // Generate data internally (deterministic)
    std::mt19937 gen(42);
    std::uniform_int_distribution<int> dist(0, 1000000);
    int* data = new int[N];
    for (int i = 0; i < N; i++) data[i] = dist(gen);
    std::sort(data, data + N); // pre-sort for two-pointer potential
    // O(n^2) brute force: check all pairs
    int count = 0;
    for (int i = 0; i < N; i++)
        for (int j = i + 1; j < N; j++)
            if (data[i] + data[j] == TARGET) count++;
    std::cout << count << std::endl;
    delete[] data;
    return 0;
}
