import 'package:flutter/material.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:latlong2/latlong.dart';
import '../layers/offline_map_theme.dart';
import '../models/map_pin.dart';
import '../models/sea_region.dart';
import '../services/offline_map_data.dart';
import '../services/pin_repository.dart';
import '../services/sea_camera_constraint.dart';
import '../widgets/map_pin_actions.dart';
import '../widgets/offline_map_surface.dart';
import '../services/route_planner.dart';

/// Local SEA basemap, offline place search and device-local saved pins.
class OdysseyMapScreen extends StatefulWidget {
  const OdysseyMapScreen({
    super.key,
    this.active = true,
    this.theme,
    this.mapController,
    this.layers = const [],
    this.showZoomControls = true,
    this.controlsTop = 16,
    this.attributionBottom = 16,
    this.onMapReady,
    this.assetBundle,
    this.pinRepository,
    this.onDirectionsChanged,
  });
  final bool active;
  final ThemeData? theme;
  final MapController? mapController;
  final List<Widget> layers;
  final bool showZoomControls;
  final double controlsTop;
  final double attributionBottom;
  final VoidCallback? onMapReady;
  final AssetBundle? assetBundle;
  final PinRepository? pinRepository;
  final ValueChanged<bool>? onDirectionsChanged;
  @override
  State<OdysseyMapScreen> createState() => _OdysseyMapScreenState();
}

class _OdysseyMapScreenState extends State<OdysseyMapScreen> {
  late final _controller = widget.mapController ?? MapController();
  late final _data = OfflineMapData(
    bundle: widget.assetBundle,
    pinRepository: widget.pinRepository,
  );
  late final _actions = MapPinActions(
    controller: _controller,
    data: _data,
    alive: () => mounted && widget.active,
    onCandidate: (pin) {
      if (mounted) setState(() => _candidate = pin);
    },
  );
  MapPin? _candidate;
  late final _planner=RoutePlanner(()=>_data.assets!,_controller);
  bool _directionsOpened=false;
  void _routingChanged() {
    if(_directionsOpened==_planner.opened) return;
    _directionsOpened=_planner.opened;
    widget.onDirectionsChanged?.call(_directionsOpened);
  }
  var _center = const LatLng(9, 116.5);
  double _zoom = 4.5;

  @override
  void initState() {
    super.initState();
    _planner.addListener(_routingChanged);
    _data.addListener(_changed);
    if (widget.active) _data.load();
  }

  void _changed() {
    if (mounted) setState(() {});
  }

  @override
  void didUpdateWidget(covariant OdysseyMapScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (!widget.active) {
      _data.releaseCaches();
    } else if (!oldWidget.active) {
      _data.source?.resume();
      if (_data.source == null) _data.load();
    }
  }

  @override
  void dispose() {
    _data.removeListener(_changed);
    _data.dispose();
    _planner.removeListener(_routingChanged);
    _planner.dispose();
    if (widget.mapController == null) _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final base = widget.theme ?? Theme.of(context);
    final packaged = _data.assets?.prefix.startsWith('packages/') ?? true;
    return Theme(
      data: base.copyWith(
        textTheme: base.textTheme.apply(
          fontFamilyFallback: offlineFontFamilies(packaged),
        ),
      ),
      child: Builder(builder: _buildMap),
    );
  }

  Widget _buildMap(BuildContext context) {
    if (!widget.active) {
      return ColoredBox(color: Theme.of(context).colorScheme.surface);
    }
    if (_data.source == null) {
      return OfflinePackState(
        loading: _data.loading,
        problem: _data.problem,
        onRetry: _data.load,
      );
    }
    return OfflineMapSurface(
      controller: _controller,
      planner: _planner,
      data: _data,
      actions: _actions,
      layers: widget.layers,
      candidate: _candidate,
      showZoomControls: widget.showZoomControls,
      controlsTop: widget.controlsTop,
      attributionBottom: widget.attributionBottom,
      options: MapOptions(
        initialCenter: _center,
        initialZoom: _zoom,
        minZoom: 3,
        maxZoom: 16,
        cameraConstraint: const SeaCameraConstraint(),
        interactionOptions: const InteractionOptions(
          flags: InteractiveFlag.all & ~InteractiveFlag.rotate,
        ),
        onMapReady: widget.onMapReady,
        onMapEvent: (event) {
          if (event is MapEventNonRotatedSizeChange) {
            final camera = _controller.camera;
            _controller.move(camera.center, camera.zoom);
          }
        },
        onPositionChanged: (camera, _) {
          _center = camera.center;
          _zoom = camera.zoom;
        },
        onTap: (_, point) {
          if(_planner.consumeTap(point)) return;
          if (odysseySeaBounds.contains(point)) {
            FocusScope.of(context).unfocus();
            _actions.edit(context, point);
          }
        },
      ),
    );
  }
}
