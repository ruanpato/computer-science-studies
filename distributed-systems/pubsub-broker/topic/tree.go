package topic

import "strings"

// Tree keeps values under topic filters and finds those whose filter matches a name, without looking at
// every filter. Each edge is one level of a filter; + and # are edges like the others, and a search follows
// the edge of the level and that of +. K is who subscribed, V what goes with the subscription.
//
// A Tree may be read by several goroutines at a time, and changed by one while nobody reads it.
type Tree[K comparable, V any] struct {
	root node[K, V]
	size int
}

type node[K comparable, V any] struct {
	children map[string]*node[K, V]
	values   map[K]V
}

// Len gives the number of subscriptions.
func (t *Tree[K, V]) Len() int { return t.size }

// Set subscribes key to a filter, or changes its value when it already was.
func (t *Tree[K, V]) Set(filter string, key K, value V) {
	n := &t.root
	for level := range strings.SplitSeq(filter, "/") {
		next := n.children[level]
		if next == nil {
			next = &node[K, V]{}
			if n.children == nil {
				n.children = map[string]*node[K, V]{}
			}
			n.children[level] = next
		}
		n = next
	}
	if n.values == nil {
		n.values = map[K]V{}
	}
	if _, old := n.values[key]; !old {
		t.size++
	}
	n.values[key] = value
}

// Delete takes the subscription of key to a filter back, and the branches that only it needed. It tells
// whether there was one.
func (t *Tree[K, V]) Delete(filter string, key K) bool {
	levels := strings.Split(filter, "/")
	path := []*node[K, V]{&t.root}
	for _, level := range levels {
		next := path[len(path)-1].children[level]
		if next == nil {
			return false
		}
		path = append(path, next)
	}
	last := path[len(path)-1]
	if _, ok := last.values[key]; !ok {
		return false
	}
	delete(last.values, key)
	t.size--
	for i := len(levels); i > 0 && len(path[i].values) == 0 && len(path[i].children) == 0; i-- {
		delete(path[i-1].children, levels[i-1])
	}
	return true
}

// Visit calls f for each subscription whose filter matches name. A key with two filters that match comes
// twice.
func (t *Tree[K, V]) Visit(name string, f func(key K, value V)) {
	t.root.visit(name, true, name[0] != '$', f)
}

// visit goes on with the levels of name that are left; more is false when there are none. wild tells whether
// this level may be matched by a wildcard.
func (n *node[K, V]) visit(name string, more, wild bool, f func(K, V)) {
	if n.children == nil && !(!more && n.values != nil) {
		return
	}
	if wild {
		if all := n.children["#"]; all != nil {
			all.each(f)
		}
	}
	if !more {
		n.each(f)
		return
	}
	level, rest, restMore := strings.Cut(name, "/")
	if next := n.children[level]; next != nil {
		next.visit(rest, restMore, true, f)
	}
	if next := n.children["+"]; next != nil && wild {
		next.visit(rest, restMore, true, f)
	}
}

func (n *node[K, V]) each(f func(K, V)) {
	for k, v := range n.values {
		f(k, v)
	}
}
