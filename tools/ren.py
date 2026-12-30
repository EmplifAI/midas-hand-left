import vtk,numpy as np,colorsys
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
def actor(m,c,op=1):
    p=vtk.vtkPolyData();P=vtk.vtkPoints();P.SetData(numpy_to_vtk(np.asarray(m.vertices,float),deep=1));p.SetPoints(P)
    f=np.asarray(m.faces,np.int64);ca=vtk.vtkCellArray();ca.SetCells(len(f),numpy_to_vtkIdTypeArray(np.c_[np.full(len(f),3),f].ravel(),deep=1));p.SetPolys(ca)
    n=vtk.vtkPolyDataNormals();n.SetInputData(p);n.SetFeatureAngle(30);mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(n.GetOutputPort());mp.ScalarVisibilityOff()
    a=vtk.vtkActor();a.SetMapper(mp);a.GetProperty().SetColor(*c);a.GetProperty().SetOpacity(op);return a
def label(t,pos,s=3):
    a=vtk.vtkBillboardTextActor3D();a.SetInput(t);a.SetPosition(*pos);a.GetTextProperty().SetFontSize(15);a.GetTextProperty().SetColor(0,0,0);return a
def render(views,out,size=(1500,1100),labels=()):
    """views: list of (items[(mesh,color,op)], dir, up)"""
    w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(*size);k=len(views);nc=int(np.ceil(np.sqrt(k)));nr=int(np.ceil(k/nc))
    for i,v in enumerate(views):
        items,d,up=v[:3];r=vtk.vtkRenderer();r.SetBackground(1,1,1);cx,cy=i%nc,nr-1-i//nc
        r.SetViewport(cx/nc,cy/nr,(cx+1)/nc,(cy+1)/nr)
        for it in items:r.AddActor(actor(*it))
        for l in (v[3] if len(v)>3 else []):r.AddActor(label(*l))
        c=r.GetActiveCamera();c.SetFocalPoint(0,0,0);c.SetPosition(*[-x for x in d]);c.SetViewUp(*up);c.ParallelProjectionOn();r.ResetCamera();c.Zoom(1.15);w.AddRenderer(r)
    w.SetMultiSamples(8);w.Render();g=vtk.vtkWindowToImageFilter();g.SetInput(w);g.ReadFrontBufferOff();q=vtk.vtkPNGWriter();q.SetFileName(out);q.SetInputConnection(g.GetOutputPort());q.Write()
def pal(i,n):return colorsys.hsv_to_rgb(i/n,.55,.9)
