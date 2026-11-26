package main

import "fmt"

func greeting(name string) string {
	return "hello from " + name
}

func main() {
	fmt.Println(greeting("Go"))
}
