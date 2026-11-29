import 'dart:async';
import 'package:flutter/material.dart';
import '../models/offline_place.dart';
import '../services/offline_place_index.dart';
import 'search_results.dart';

class OfflineSearch extends StatefulWidget {
  const OfflineSearch({
    super.key,
    required this.index,
    required this.onSelected,
    required this.onSavedPins,
    required this.pinCount,
  });
  final OfflinePlaceIndex index;
  final ValueChanged<OfflinePlace> onSelected;
  final VoidCallback onSavedPins;
  final int pinCount;
  @override
  State<OfflineSearch> createState() => _OfflineSearchState();
}

class _OfflineSearchState extends State<OfflineSearch> {
  final _text = TextEditingController();
  Timer? _debounce;
  int _request = 0;
  bool _busy = false;
  bool _showResults = false;
  String? _message;
  List<OfflinePlace> _results = [];

  @override
  void dispose() {
    _debounce?.cancel();
    _request++;
    _text.dispose();
    super.dispose();
  }

  void _changed(String query) {
    widget.index.cancel();
    _debounce?.cancel();
    final request = ++_request;
    setState(() {
      _results = [];
      _message = null;
      _busy = query.trim().runes.length >= 2;
      _showResults = query.trim().isNotEmpty;
      if (!_busy) _message = 'Type at least two characters.';
    });
    if (!_busy) return;
    _debounce = Timer(const Duration(milliseconds: 250), () async {
      try {
        final results = await widget.index.search(query);
        if (!mounted || request != _request) return;
        setState(() {
          _results = results;
          _busy = false;
        });
      } on Object {
        if (!mounted || request != _request) return;
        setState(() {
          _busy = false;
          _message = 'Search could not be read. Try typing again.';
        });
      }
    });
  }

  void _clear() {
    widget.index.cancel();
    _debounce?.cancel();
    _request++;
    _text.clear();
    setState(() {
      _showResults = false;
      _busy = false;
      _results = [];
    });
  }

  @override
  Widget build(BuildContext context) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      Row(
        children: [
          Expanded(
            child: Material(
              elevation: 2,
              borderRadius: BorderRadius.circular(24),
              child: TextField(
                controller: _text,
                onChanged: _changed,
                textInputAction: TextInputAction.search,
                onTapOutside: (_) => FocusScope.of(context).unfocus(),
                decoration: InputDecoration(
                  hintText: 'Search offline',
                  prefixIcon: const Icon(Icons.search, size: 20),
                  suffixIcon: _busy
                      ? const Padding(
                          padding: EdgeInsets.all(14),
                          child: SizedBox(
                            width: 18,
                            height: 18,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          ),
                        )
                      : _text.text.isEmpty
                      ? null
                      : IconButton(
                          tooltip: 'Clear search',
                          onPressed: _clear,
                          icon: const Icon(Icons.close, size: 18),
                        ),
                  border: OutlineInputBorder(
                    borderRadius: BorderRadius.circular(24),
                  ),
                  contentPadding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 12,
                  ),
                ),
              ),
            ),
          ),
          const SizedBox(width: 6),
          IconButton.filledTonal(
            tooltip: 'Saved pins (${widget.pinCount})',
            onPressed: () {
              FocusScope.of(context).unfocus();
              widget.onSavedPins();
            },
            icon: Badge(
              isLabelVisible: widget.pinCount > 0,
              label: Text('${widget.pinCount}'),
              child: const Icon(Icons.bookmark_outline),
            ),
          ),
        ],
      ),
      if (_showResults && !_busy) ...[
        const SizedBox(height: 6),
        OfflineSearchResults(
          results: _results,
          message: _message,
          onSelected: (place) {
            _clear();
            FocusScope.of(context).unfocus();
            widget.onSelected(place);
          },
        ),
      ],
    ],
  );
}
